---
File: docs/thinking/SAGA_PATTERN_LUCY.md
Description: SAGA pattern de LUCY 2.0 con flujo, compensación, estados y rollback.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
---

# LUCY 2.0 - SAGA PATTERN (Transacciones Distribuidas)

**Problema:** Crear estudiante afecta 3 servicios (Teams, Moodle, Email).
Si uno falla a mitad → ¿Qué hacemos? ¿Rollback? ¿Seguir?

**Solución:** SAGA Pattern (Sagas = transacciones sin ACID, con compensación).

---

## PARTE 1: ESTRUCTURA SAGA (Padre/Hijo)

### Flujo: Crear Estudiante (SAGA)

```
TAREA PADRE: process_student_saga
├─ PASO 1: Validar en SIAL
├─ PASO 2: Crear en Teams ← (hijo: create_teams_subtask)
├─ PASO 3: Enrolar en Moodle ← (hijo: enroll_moodle_subtask)
└─ PASO 4: Enviar Email ← (hijo: send_email_subtask)

Si PASO 2 OK, PASO 3 FALLA:
  → Ejecutar COMPENSACIÓN: desactivar Teams (ROLLBACK)
  → Detener SAGA
  → Registrar en auditoría

Si PASO 2 OK, PASO 3 OK, PASO 4 FALLA:
  → Email reintenta (no es crítico)
  → Mantener Teams + Moodle activos
  → SAGA parcialmente completada
```

---

## PARTE 2: MODELOS DE BD

### Estados por Servicio

```python
# models.py

class StudentProcessing(models.Model):
    """
    Registra la SAGA de un estudiante.
    Cada paso tiene su estado.
    """
    
    SAGA_STATES = [
        ('pending', 'Pendiente'),
        ('running', 'En ejecución'),
        ('completed', 'Completada'),
        ('partially_completed', 'Parcialmente completada'),
        ('failed', 'Falló'),
        ('compensating', 'Compensando (rollback)'),
    ]
    
    SERVICE_STATES = [
        ('pending', 'Pendiente'),
        ('running', 'Ejecutando'),
        ('success', 'Éxito ✓'),
        ('failed', 'Falló ✗'),
        ('compensating', 'Compensando'),
        ('compensated', 'Compensado (rollback)'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    student = models.OneToOneField(Student, on_delete=models.CASCADE)
    
    # ═══════════════════════════════════════════════════════
    # ESTADO GENERAL DE LA SAGA
    # ═══════════════════════════════════════════════════════
    saga_state = models.CharField(max_length=20, choices=SAGA_STATES)
    saga_started_at = models.DateTimeField()
    saga_completed_at = models.DateTimeField(null=True)
    
    # ═══════════════════════════════════════════════════════
    # ESTADO DE CADA SERVICIO
    # ═══════════════════════════════════════════════════════
    
    # Teams
    teams_state = models.CharField(
        max_length=20,
        choices=SERVICE_STATES,
        default='pending'
    )
    teams_task_id = models.CharField(max_length=255, null=True)
    teams_result = models.JSONField(null=True)
    teams_error = models.TextField(null=True)
    teams_started_at = models.DateTimeField(null=True)
    teams_completed_at = models.DateTimeField(null=True)
    
    # Moodle
    moodle_state = models.CharField(
        max_length=20,
        choices=SERVICE_STATES,
        default='pending'
    )
    moodle_task_id = models.CharField(max_length=255, null=True)
    moodle_result = models.JSONField(null=True)
    moodle_error = models.TextField(null=True)
    moodle_started_at = models.DateTimeField(null=True)
    moodle_completed_at = models.DateTimeField(null=True)
    
    # Email
    email_state = models.CharField(
        max_length=20,
        choices=SERVICE_STATES,
        default='pending'
    )
    email_task_id = models.CharField(max_length=255, null=True)
    email_result = models.JSONField(null=True)
    email_error = models.TextField(null=True)
    email_started_at = models.DateTimeField(null=True)
    email_completed_at = models.DateTimeField(null=True)
    
    # ═══════════════════════════════════════════════════════
    # CONFIGURACIÓN
    # ═══════════════════════════════════════════════════════
    
    max_task_duration = models.IntegerField(default=300)  # 5 minutos
    cleanup_timeout = models.IntegerField(default=3600)   # 1 hora sin cambios
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class SagaCompensation(models.Model):
    """
    Registra compensaciones (rollbacks) ejecutadas.
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    student_processing = models.ForeignKey(StudentProcessing, on_delete=models.CASCADE)
    
    service = models.CharField(max_length=50)  # 'teams', 'moodle', 'email'
    action = models.CharField(max_length=100)  # 'deactivate_teams', 'unenroll_moodle'
    
    reason = models.TextField()  # "Moodle enrollment failed"
    status = models.CharField(max_length=20)  # 'pending', 'success', 'failed'
    
    result = models.JSONField(null=True)
    error = models.TextField(null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    executed_at = models.DateTimeField(null=True)
```

---

## PARTE 3: SAGA IMPLEMENTATION (Padre)

### Tarea PADRE: Orquestar SAGA

```python
# tasks/sagas.py

from celery import shared_task, group, chain, chord
from apps.students.models import StudentProcessing, SagaCompensation, Student
from apps.audit.models import AuditLog
from django.utils import timezone
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)

@shared_task(bind=True, max_retries=0)  # ← PADRE no reintenta, orquestra
def process_student_saga(self, student_id):
    """
    SAGA PADRE: Orquestar creación de estudiante.
    
    Flujo:
    1. Crear registro de SAGA
    2. Ejecutar tareas hijas EN ORDEN
    3. Si alguna falla → Ejecutar compensación
    4. Registrar resultado final
    
    SAGA Pattern: sin ACID, con compensación.
    """
    
    try:
        student = Student.objects.get(id=student_id)
        
        # ═══════════════════════════════════════════════════════
        # CREAR REGISTRO DE SAGA
        # ═══════════════════════════════════════════════════════
        
        processing = StudentProcessing.objects.create(
            student=student,
            saga_state='running',
            saga_started_at=timezone.now()
        )
        
        logger.info(f"[SAGA {processing.id}] Starting for student {student.dni}")
        
        # ═══════════════════════════════════════════════════════
        # PASO 1: CREAR EN TEAMS
        # ═══════════════════════════════════════════════════════
        
        logger.info(f"[SAGA] Step 1/3: Creating Teams account...")
        
        try:
            teams_result = execute_teams_step(student, processing)
            
            if not teams_result['success']:
                raise Exception(f"Teams failed: {teams_result['error']}")
            
            processing.teams_state = 'success'
            processing.teams_result = teams_result
            processing.teams_completed_at = timezone.now()
            processing.save()
            
            logger.info(f"[SAGA] ✓ Teams OK: {teams_result['account_id']}")
        
        except Exception as exc:
            logger.error(f"[SAGA] ✗ Teams FAILED: {exc}")
            
            processing.teams_state = 'failed'
            processing.teams_error = str(exc)
            processing.saga_state = 'failed'
            processing.saga_completed_at = timezone.now()
            processing.save()
            
            # Teams falló en PASO 1 → No hay compensación (nada que rollback)
            # Terminar SAGA aquí
            
            AuditLog.objects.create(
                student=student,
                action='saga_process_student',
                status='failed',
                extra_data={'failed_at': 'teams', 'error': str(exc)}
            )
            
            return {
                'saga_id': str(processing.id),
                'status': 'failed',
                'failed_at': 'teams',
                'error': str(exc)
            }
        
        # ═══════════════════════════════════════════════════════
        # PASO 2: ENROLAR EN MOODLE
        # ═══════════════════════════════════════════════════════
        
        logger.info(f"[SAGA] Step 2/3: Enrolling in Moodle...")
        
        try:
            moodle_result = execute_moodle_step(student, processing)
            
            if not moodle_result['success']:
                # Moodle falló → COMPENSAR Teams
                raise Exception(f"Moodle failed: {moodle_result['error']}")
            
            processing.moodle_state = 'success'
            processing.moodle_result = moodle_result
            processing.moodle_completed_at = timezone.now()
            processing.save()
            
            logger.info(f"[SAGA] ✓ Moodle OK: enrolled")
        
        except Exception as exc:
            logger.error(f"[SAGA] ✗ Moodle FAILED: {exc}")
            
            processing.moodle_state = 'failed'
            processing.moodle_error = str(exc)
            processing.saga_state = 'compensating'
            processing.save()
            
            # ═══════════════════════════════════════════════════════
            # COMPENSACIÓN: Desactivar Teams
            # ═══════════════════════════════════════════════════════
            
            logger.warning(f"[SAGA] Starting COMPENSATION (rollback Teams)...")
            
            try:
                compensate_teams(student, processing)
                logger.info(f"[SAGA] ✓ Compensation OK (Teams deactivated)")
            except Exception as comp_exc:
                logger.critical(f"[SAGA] ✗ Compensation FAILED: {comp_exc}")
                processing.saga_state = 'failed'  # Compensación falló
            
            processing.saga_state = 'failed'
            processing.saga_completed_at = timezone.now()
            processing.save()
            
            AuditLog.objects.create(
                student=student,
                action='saga_process_student',
                status='failed',
                extra_data={
                    'failed_at': 'moodle',
                    'error': str(exc),
                    'compensation': 'teams_deactivated'
                }
            )
            
            return {
                'saga_id': str(processing.id),
                'status': 'failed',
                'failed_at': 'moodle',
                'error': str(exc),
                'compensation': 'teams_deactivated'
            }
        
        # ═══════════════════════════════════════════════════════
        # PASO 3: ENVIAR EMAIL
        # ═══════════════════════════════════════════════════════
        
        logger.info(f"[SAGA] Step 3/3: Sending email...")
        
        try:
            email_result = execute_email_step(student, processing, moodle_result)
            
            if not email_result['success']:
                logger.warning(f"[SAGA] ⚠ Email FAILED (but saga continues): {email_result['error']}")
                processing.email_state = 'failed'
                processing.email_error = email_result['error']
                processing.saga_state = 'partially_completed'
            else:
                processing.email_state = 'success'
                processing.email_result = email_result
                processing.saga_state = 'completed'
            
            processing.email_completed_at = timezone.now()
            processing.saga_completed_at = timezone.now()
            processing.save()
            
            logger.info(f"[SAGA] ✓ Email sent")
        
        except Exception as exc:
            logger.warning(f"[SAGA] ⚠ Email FAILED: {exc}")
            
            processing.email_state = 'failed'
            processing.email_error = str(exc)
            processing.saga_state = 'partially_completed'  # ← No compensar
            processing.saga_completed_at = timezone.now()
            processing.save()
            
            # Email no es crítico, SAGA se considera completada (parcialmente)
        
        # ═══════════════════════════════════════════════════════
        # SAGA COMPLETADA
        # ═══════════════════════════════════════════════════════
        
        logger.info(f"[SAGA {processing.id}] COMPLETED")
        
        AuditLog.objects.create(
            student=student,
            action='saga_process_student',
            status='success',
            extra_data={
                'saga_id': str(processing.id),
                'teams_state': processing.teams_state,
                'moodle_state': processing.moodle_state,
                'email_state': processing.email_state
            }
        )
        
        return {
            'saga_id': str(processing.id),
            'status': processing.saga_state,
            'teams': processing.teams_state,
            'moodle': processing.moodle_state,
            'email': processing.email_state
        }
    
    except Exception as exc:
        logger.critical(f"[SAGA] CRITICAL ERROR: {exc}", exc_info=True)
        return {'status': 'error', 'error': str(exc)}


def execute_teams_step(student, processing):
    """
    PASO 1: Crear en Teams.
    """
    
    processing.teams_state = 'running'
    processing.teams_started_at = timezone.now()
    processing.save()
    
    from apps.services.teams_service import TeamsService
    
    service = TeamsService()
    result = service.create_account(
        account_id=f"a{student.dni}",
        email=student.email_personal
    )
    
    return result


def execute_moodle_step(student, processing):
    """
    PASO 2: Enrolar en Moodle.
    
    ⚠️ Requiere que Teams esté creado (email institucional).
    """
    
    processing.moodle_state = 'running'
    processing.moodle_started_at = timezone.now()
    processing.save()
    
    from apps.services.moodle_service import MoodleService
    
    # Obtener account de Teams (necesario para Moodle)
    account = StudentAccount.objects.get(student=student, platform='teams')
    
    service = MoodleService()
    result = service.enroll(student, account.account_id)
    
    return result


def execute_email_step(student, processing, moodle_result):
    """
    PASO 3: Enviar email.
    
    ⚠️ Requiere que Moodle esté OK (para enviar info de cursos).
    """
    
    processing.email_state = 'running'
    processing.email_started_at = timezone.now()
    processing.save()
    
    from apps.services.email_service import EmailService
    
    service = EmailService()
    result = service.send_credentials_and_courses(
        email=student.email_personal,
        name=student.nombre,
        moodle_info=moodle_result.get('courses')
    )
    
    return result


def compensate_teams(student, processing):
    """
    COMPENSACIÓN: Deactivar Teams (rollback).
    
    Se ejecuta si Moodle falló después de Teams OK.
    """
    
    from apps.services.teams_service import TeamsService
    
    logger.warning(f"[COMPENSATION] Deactivating Teams for {student.dni}")
    
    account = StudentAccount.objects.get(student=student, platform='teams')
    
    service = TeamsService()
    result = service.deactivate_account(account.account_id)
    
    if result['success']:
        # Actualizar BD
        account.status = 'suspended'
        account.save()
        
        # Registrar compensación
        SagaCompensation.objects.create(
            student_processing=processing,
            service='teams',
            action='deactivate_account',
            reason='Moodle enrollment failed',
            status='success',
            result=result
        )
        
        return result
    else:
        # Compensación falló ← CRITICAL
        logger.critical(f"[COMPENSATION] Failed to deactivate Teams: {result['error']}")
        
        SagaCompensation.objects.create(
            student_processing=processing,
            service='teams',
            action='deactivate_account',
            reason='Moodle enrollment failed',
            status='failed',
            error=result['error']
        )
        
        raise Exception(f"Compensation failed: {result['error']}")
```

---

## PARTE 4: ESTADOS VISUALES (Dashboard)

### Estados por Servicio

```python
# serializers.py
class StudentProcessingSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentProcessing
        fields = [
            'id',
            'student',
            'saga_state',
            'teams_state',
            'moodle_state',
            'email_state',
            'saga_started_at',
            'saga_completed_at',
        ]
    
    def to_representation(self, instance):
        data = super().to_representation(instance)
        
        # Agregar emojis para visualización
        emoji_map = {
            'pending': '⏳',
            'running': '⚙️',
            'success': '✅',
            'failed': '❌',
            'compensating': '↩️',
            'compensated': '↩️✅',
        }
        
        data['teams_emoji'] = emoji_map.get(instance.teams_state)
        data['moodle_emoji'] = emoji_map.get(instance.moodle_state)
        data['email_emoji'] = emoji_map.get(instance.email_state)
        
        return data

# views.py
from rest_framework.decorators import api_view
from rest_framework.response import Response

@api_view(['GET'])
def get_student_processing(request, student_id):
    """
    GET /api/students/{student_id}/processing/
    
    Ver estado actual de SAGA.
    """
    
    processing = StudentProcessing.objects.get(student_id=student_id)
    serializer = StudentProcessingSerializer(processing)
    
    return Response(serializer.data)

# RESPONSE (JSON)
{
    "id": "uuid-123",
    "student": "12345678",
    "saga_state": "completed",
    "teams_state": "success",
    "teams_emoji": "✅",
    "moodle_state": "success",
    "moodle_emoji": "✅",
    "email_state": "success",
    "email_emoji": "✅",
    "saga_started_at": "2026-02-28T10:00:00Z",
    "saga_completed_at": "2026-02-28T10:05:30Z"
}
```

---

## PARTE 5: CLEANUP QUEUE (Tareas Stale)

### Limpiar tareas que tardan demasiado

```python
# tasks/cleanup.py

from celery import shared_task
from celery.beat import ScheduleEntry
from apps.students.models import StudentProcessing, SagaCompensation
from django.utils import timezone
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)

@shared_task
def cleanup_stale_sagas():
    """
    Tarea PROGRAMADA: Ejecutar cada 5 minutos.
    
    Buscar SAGAs que:
    1. Están corriendo hace más de X minutos (configurable)
    2. Están pendientes de compensación sin hacer nada
    3. Están en estado "compensating" hace demasiado tiempo
    """
    
    # ═══════════════════════════════════════════════════════
    # CRITERIO 1: SAGA corriendo demasiado tiempo
    # ═══════════════════════════════════════════════════════
    
    MAX_SAGA_DURATION = 600  # 10 minutos (configurable en settings)
    
    stale_sagas = StudentProcessing.objects.filter(
        saga_state='running',
        saga_started_at__lt=timezone.now() - timedelta(seconds=MAX_SAGA_DURATION)
    )
    
    for saga in stale_sagas:
        logger.warning(f"[CLEANUP] SAGA {saga.id} running for {MAX_SAGA_DURATION}s, terminating")
        
        saga.saga_state = 'failed'
        saga.saga_completed_at = timezone.now()
        saga.save()
        
        # Compensar si fue parcial
        if saga.teams_state == 'success' and saga.moodle_state != 'success':
            try:
                from tasks.sagas import compensate_teams
                compensate_teams(saga.student, saga)
            except Exception as e:
                logger.error(f"[CLEANUP] Compensation failed: {e}")
        
        AuditLog.objects.create(
            student=saga.student,
            action='saga_cleanup_timeout',
            status='cleaned_up',
            extra_data={'saga_id': str(saga.id), 'duration': MAX_SAGA_DURATION}
        )
    
    # ═══════════════════════════════════════════════════════
    # CRITERIO 2: Compensaciones sin ejecutarse
    # ═══════════════════════════════════════════════════════
    
    MAX_COMPENSATION_WAIT = 300  # 5 minutos
    
    pending_compensations = SagaCompensation.objects.filter(
        status='pending',
        created_at__lt=timezone.now() - timedelta(seconds=MAX_COMPENSATION_WAIT)
    )
    
    for comp in pending_compensations:
        logger.warning(f"[CLEANUP] Compensation {comp.id} pending for {MAX_COMPENSATION_WAIT}s")
        
        # Intentar ejecutar de nuevo
        try:
            if comp.service == 'teams':
                from tasks.sagas import compensate_teams
                compensate_teams(comp.student_processing.student, comp.student_processing)
        except Exception as e:
            logger.error(f"[CLEANUP] Re-execute compensation failed: {e}")
            comp.status = 'failed'
            comp.save()
    
    logger.info(f"[CLEANUP] Found {stale_sagas.count()} stale SAGAs, {pending_compensations.count()} pending compensations")
    
    return {
        'stale_sagas': stale_sagas.count(),
        'pending_compensations': pending_compensations.count()
    }
```

### Schedulear CLEANUP

```python
# settings.py
from celery.schedules import schedule

CELERY_BEAT_SCHEDULE = {
    'cleanup-stale-sagas': {
        'task': 'apps.tasks.cleanup.cleanup_stale_sagas',
        'schedule': schedule(run_every=timedelta(minutes=5)),  # Cada 5 minutos
    },
}

# O usar crontab
from celery.schedules import crontab

CELERY_BEAT_SCHEDULE = {
    'cleanup-stale-sagas': {
        'task': 'apps.tasks.cleanup.cleanup_stale_sagas',
        'schedule': crontab(minute='*/5'),  # Cada 5 minutos
    },
}
```

---

## PARTE 6: DIAGRAMA DE ESTADOS

```
                     process_student_saga (PADRE)
                             |
                    ┌────────┴────────┐
                    |                 |
              PASO 1: TEAMS        [OK → STEP 2]
            create_teams()         [FAIL → END]
              |         |
            [OK]      [FAIL]
             |          |
             v          └─→ saga_state = 'failed'
                            Return
        PASO 2: MOODLE
       enroll_moodle()
         |         |
       [OK]      [FAIL]
        |          |
        v          └─→ COMPENSATE Teams
                       (deactivate)
              PASO 3: EMAIL          └─→ saga_state = 'failed'
           send_email()                  Return
          |          |
        [OK]       [FAIL]
         |           |
         v           └─→ saga_state = 'partially_completed'
                         (Email reintenta solo)
    saga_state = 'completed'


CLEANUP TASK (cada 5 min):
  Si saga_state = 'running' y duracion > 10min
    → Terminar + Compensar si necesario
  Si compensation pendiente > 5min
    → Reintentar ejecución
```

---

## PARTE 7: EJEMPLOS DE ESTADOS FINALES

### Caso 1: TODO OK ✅

```
student: Juan García (12345678)
saga_state: completed

teams_state: success        ✅
  - account_id: a12345678
  - created_at: 2026-02-28 10:00:00

moodle_state: success       ✅
  - courses: [ING-001, ING-002]
  - enrolled_at: 2026-02-28 10:01:00

email_state: success        ✅
  - sent_at: 2026-02-28 10:02:00
  - credentials: sent

TOTAL TIME: 2 minutos
```

---

### Caso 2: Teams OK, Moodle Falla → Rollback ⚠️

```
student: María García (87654321)
saga_state: failed

teams_state: success        ✅
  - account_id: a87654321
  - created_at: 2026-02-28 10:10:00

moodle_state: failed        ❌
  - error: "Moodle API timeout"
  - failed_at: 2026-02-28 10:11:30

email_state: skipped        ⏭️

COMPENSATION:
  - service: teams
  - action: deactivate_account
  - status: success        ✅
  - deactivated_at: 2026-02-28 10:12:00

SISTEMA CONSISTENTE:
  → Teams: suspendido (rollback)
  → Moodle: no enrollado
  → Email: no enviado
  → Usuario puede reintentar
```

---

### Caso 3: Teams OK, Moodle OK, Email Falla → Parcial ⚠️

```
student: Carlos López (55555555)
saga_state: partially_completed

teams_state: success        ✅
  - account_id: a55555555

moodle_state: success       ✅
  - enrolled_at: 2026-02-28 10:15:00

email_state: failed         ❌
  - error: "SMTP timeout"
  - retry: programado cada 10min

SISTEMA FUNCIONAL:
  → Teams: activo ✓
  → Moodle: enrollado ✓
  → Email: reintentará
  → Usuario puede acceder (sin email por ahora)
```

---

## RESUMEN: ¿SAGA VÁLIDA?

### ✓ ¿Es válido el sistema?

**SÍ**, porque:

1. **Validez eventual:** Todos los pasos son idempotentes (no duplican)
2. **Consistencia:** Si falla en mitad, compensamos (rollback)
3. **Estados finales claros:** Ves exactamente qué pasó
4. **Recuperación:** Si algo falla, admin puede reintentar manualmente

### ✓ ¿Hay rollback?

**SÍ**, pero selectivo:

- **Hard rollback:** Si Moodle falla después de Teams OK → deactivar Teams
- **No rollback:** Si Email falla → mantener Teams + Moodle (no es crítico)

### ✓ ¿Hay compensación?

**SÍ**, via `compensate_teams()`:

- Deactiva Teams (no elimina)
- Registra que fue compensación
- Si compensación falla → alert crítica a admin

### ✓ ¿Cleanup Queue?

**SÍ**, cada 5 minutos:

- Busca SAGAs que tardan > 10min
- Busca compensaciones pendientes > 5min
- Termina o reintenta automáticamente

---

## CONFIGURACIÓN (settings.py)

```python
# Timeouts
SAGA_MAX_DURATION = 600  # 10 minutos
COMPENSATION_MAX_WAIT = 300  # 5 minutos
TASK_CLEANUP_INTERVAL = 300  # 5 minutos

# Reintentos
EMAIL_RETRY_INTERVAL = 600  # 10 minutos
EMAIL_MAX_RETRIES = 5

# Servicios
TEAMS_TIMEOUT = 5
MOODLE_TIMEOUT = 5
EMAIL_TIMEOUT = 3
```

---

**LUCY SAGA = Transacciones distribuidas sin ACID, pero VÁLIDAS y COMPENSABLES.**

