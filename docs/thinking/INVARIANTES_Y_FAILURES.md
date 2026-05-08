# LUCY 2.0 - INVARIANTES Y FAILURE MODES

**Diseño de Sistemas Resiliente**

---

## PARTE 1: INVARIANTES (Restricciones que NUNCA se rompen)

### INVARIANTE 1: Unicidad de Cuenta Teams

```
∀ estudiante: estudiante puede tener como máximo 1 cuenta Teams ACTIVA

Formato: a{DNI}
  Ejemplo: a12345678
  
Consecuencias:
  - Si estudiante_1 tiene 'a12345678' en Teams → nadie más puede crear esa cuenta
  - Si se intenta crear duplicada → ERROR (no reintentar, registrar y alertar)
  - Si se intenta recuperar → buscar por 'a{DNI}', devolver la existente
```

#### Implementación en BD

```python
# models.py
class StudentAccount(models.Model):
    student = models.OneToOneField(  # ← ONE-TO-ONE, no ForeignKey
        Student,
        on_delete=models.CASCADE,
        related_name='teams_account'
    )
    platform = models.CharField(max_length=20)  # 'teams'
    account_id = models.CharField(max_length=255, unique=True)  # 'a12345678'
    status = models.CharField(max_length=20)  # 'active', 'suspended'
    
    class Meta:
        unique_together = ('student', 'platform')  # ← Garantiza unicidad
```

#### En la tarea Celery (validación)

```python
@shared_task(bind=True, max_retries=3)
def create_teams_account_task(self, student_id):
    try:
        student = Student.objects.get(id=student_id)
        
        # ═══════════════════════════════════════════════════
        # INVARIANTE 1: Chequear antes de crear
        # ═══════════════════════════════════════════════════
        
        existing_account = StudentAccount.objects.filter(
            student=student,
            platform='teams'
        ).first()
        
        if existing_account:
            if existing_account.status == 'active':
                # Ya existe y activa → no crear
                logger.warning(f"Teams account already exists: {existing_account.account_id}")
                AuditLog.objects.create(
                    student=student,
                    action='create_teams',
                    status='skipped',
                    error_type='ALREADY_EXISTS',
                    error_message=f"Account {existing_account.account_id} already active"
                )
                return {
                    'status': 'skipped',
                    'reason': 'account_already_exists',
                    'account_id': existing_account.account_id
                }
            elif existing_account.status == 'suspended':
                # Existe pero suspendida → reactiVar
                logger.info(f"Reactivating suspended account: {existing_account.account_id}")
                
                account_id = existing_account.account_id
                teams_service = TeamsService()
                result = teams_service.reactivate_account(account_id)
                
                if result['success']:
                    existing_account.status = 'active'
                    existing_account.save()
                    
                    AuditLog.objects.create(
                        student=student,
                        action='reactivate_teams',
                        status='success'
                    )
                    
                    return {'status': 'reactivated', 'account_id': account_id}
                else:
                    raise Exception(result['error'])
        
        # ═══════════════════════════════════════════════════
        # Crear nueva cuenta
        # ═══════════════════════════════════════════════════
        
        account_id = f"a{student.dni}"
        teams_service = TeamsService()
        
        result = teams_service.create_account(
            account_id=account_id,
            email=student.email_personal
        )
        
        if not result['success']:
            raise Exception(result['error'])
        
        StudentAccount.objects.create(
            student=student,
            platform='teams',
            account_id=account_id,
            status='active'
        )
        
        return {'status': 'created', 'account_id': account_id}
    
    except IntegrityError as e:
        # ← Intenta crear pero BD rechaza (ya existe)
        logger.critical(f"INVARIANT VIOLATION: Duplicate Teams account for {student_id}")
        AuditLog.objects.create(
            student_id=student_id,
            action='create_teams',
            status='critical',
            error_type='INTEGRITY_CONSTRAINT',
            error_message=str(e)
        )
        # No reintentar, alertar a admin
        raise
    
    except Exception as exc:
        logger.error(f"Failed: {exc}")
        raise self.retry(exc=exc, countdown=60)
```

---

### INVARIANTE 2: Suspensión Reversible

```
∀ estudiante: status ∈ {'alumno', 'suspendido', 'eliminado'}

suspendido NO es permanente:
  - Estudiante vuelve a inscribirse → buscar por DNI
  - Si existe suspendido → reactivar
  - Si no existe → crear nuevo
  
Eliminado SÍ es permanente (soft delete, nunca hard delete)
```

#### Estados en BD

```python
# models.py
class Student(models.Model):
    ESTADOS = [
        ('alumno', 'Activo'),
        ('aspirante', 'Aspirante'),
        ('suspendido', 'Suspendido'),
        ('eliminado', 'Eliminado - Soft Delete'),
    ]
    
    dni = models.CharField(max_length=20, unique=True)  # ← Unique por DNI
    estado = models.CharField(max_length=20, choices=ESTADOS)
    deleted_at = models.DateTimeField(null=True)  # Soft delete
    
    class Meta:
        # Si quieres hardwear soft delete siempre:
        # managers = [SoftDeleteManager()]
        pass

class StudentAccount(models.Model):
    STATUSES = [
        ('active', 'Activo'),
        ('suspended', 'Suspendido'),
        ('deleted', 'Eliminado'),
    ]
    
    student = models.OneToOneField(Student, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUSES)
```

#### Proceso: Estudiante vuelve a inscribirse

```python
# Vista: estudiante completa formulario de nuevo
@api_view(['POST'])
def crear_estudiante(request):
    dni = request.data.get('dni')
    nombre = request.data.get('nombre')
    email = request.data.get('email')
    
    try:
        # ═══════════════════════════════════════════════════
        # INVARIANTE 2: Buscar por DNI (unicidad)
        # ═══════════════════════════════════════════════════
        
        student = Student.objects.filter(dni=dni).first()
        
        if student:
            # Estudiante YA existe
            
            if student.estado == 'suspendido':
                # Reactivar
                logger.info(f"Reactivating suspended student: {dni}")
                
                student.estado = 'alumno'
                student.deleted_at = None
                student.save()
                
                # Encolar para reactivar en Teams/Moodle
                task = reactivate_student_task.delay(str(student.id))
                
                return Response({
                    'status': 'reactivated',
                    'student_id': str(student.id),
                    'task_id': task.id
                })
            
            elif student.estado == 'alumno':
                # Ya está activo
                return Response({
                    'error': 'Student already active',
                    'student_id': str(student.id)
                }, status=409)
        
        else:
            # Nuevo estudiante
            student = Student.objects.create(
                dni=dni,
                nombre=nombre,
                email_personal=email,
                estado='alumno',
                source='form'
            )
            
            logger.info(f"Created new student: {dni}")
            
            task = process_student_complete.delay(str(student.id))
            
            return Response({
                'status': 'created',
                'student_id': str(student.id),
                'task_id': task.id
            })
    
    except Exception as exc:
        logger.error(f"Error: {exc}")
        return Response({'error': str(exc)}, status=500)

# Tarea Celery para reactivar
@shared_task(bind=True, max_retries=3)
def reactivate_student_task(self, student_id):
    """
    Reactivar estudiante suspendido.
    
    Flujo:
    1. Buscar cuenta Teams suspendida
    2. Reactivar en Teams
    3. Reenrolar en Moodle
    4. Enviar email nuevo
    """
    
    try:
        student = Student.objects.get(id=student_id)
        
        # Reactivar Teams
        account = StudentAccount.objects.get(student=student, platform='teams')
        if account.status == 'suspended':
            teams_service = TeamsService()
            result = teams_service.reactivate_account(account.account_id)
            
            if result['success']:
                account.status = 'active'
                account.save()
        
        # Reenrolar Moodle (si fue desenrolado)
        # moodle_service.enroll(student)
        
        # Email
        email_service = EmailService()
        email_service.send_reactivation_email(student)
        
        AuditLog.objects.create(
            student=student,
            action='reactivate_student',
            status='success'
        )
        
        return {'status': 'reactivated'}
    
    except Exception as exc:
        logger.error(f"Reactivation failed: {exc}")
        raise self.retry(exc=exc, countdown=60)
```

---

### INVARIANTE 3: SIAL Nunca Pierde Prioridad

```
∀ cambio en sistema: 
  - Si cambio viene de SIAL → SIEMPRE actualiza BD
  - Si cambio es manual → SOLO afecta a Moodle/Teams, NO a datos de Student
  
Razón: SIAL es fuente de verdad (source of truth)
```

#### Cambios SIAL vs Manuales

```python
# Cambios que VIENEN de SIAL (actualizar BD):
def process_sial_data(student_data_from_sial):
    """
    SIAL es fuente de verdad.
    Actualizar campos de Student.
    """
    student, created = Student.objects.get_or_create(
        dni=student_data_from_sial['nrodoc'],
        defaults={'source': 'sial'}
    )
    
    # ← SIEMPRE actualizar si viene de SIAL
    student.nombre = student_data_from_sial['nombre']
    student.email_personal = student_data_from_sial['email']
    student.facultad = student_data_from_sial.get('facultad')
    student.save()
    
    return student

# Cambios manuales (NO actualizar datos de Student):
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def asignar_curso_moodle(request):
    """
    Cambio manual: Asignar alumno a curso no reglamentario.
    
    NO modificamos Student (datos de SIAL).
    SOLO modificamos Moodle enrollment.
    """
    
    student_id = request.data.get('student_id')
    course_id = request.data.get('course_id')
    
    if request.user.role != 'admin':
        return Response({'error': 'Permiso denegado'}, status=403)
    
    try:
        student = Student.objects.get(id=student_id)
        
        # ← NO CAMBIAR datos de Student
        # Solo encolar en Moodle
        
        task = enroll_custom_course_task.delay(
            student_id=str(student.id),
            course_id=course_id,
            reason='manual_override'
        )
        
        # Registrar que fue decisión manual
        AuditLog.objects.create(
            student=student,
            action='enroll_custom_course',
            platform='moodle',
            status='pending',
            job_id=task.id,
            admin_user=request.user,
            extra_data={
                'reason': 'Academic decision - non-regulatory',
                'course_id': course_id
            }
        )
        
        return Response({
            'status': 'queued',
            'task_id': task.id
        })
    
    except Exception as exc:
        logger.error(f"Error: {exc}")
        return Response({'error': str(exc)}, status=500)

@shared_task(bind=True)
def enroll_custom_course_task(self, student_id, course_id, reason):
    """
    Enrolar en curso por decisión académica manual.
    Registra que fue manual, no automático.
    """
    try:
        student = Student.objects.get(id=student_id)
        moodle_service = MoodleService()
        
        result = moodle_service.enroll(student, course_id)
        
        if result['success']:
            AuditLog.objects.create(
                student=student,
                action='enroll_custom_course',
                platform='moodle',
                status='success',
                extra_data={'reason': reason, 'course_id': course_id}
            )
            return {'status': 'enrolled'}
        else:
            raise Exception(result['error'])
    
    except Exception as exc:
        logger.error(f"Custom enrollment failed: {exc}")
        raise self.retry(exc=exc, countdown=60)
```

#### Cuándo SIAL actualiza vs cuándo NO

```python
# Si SIAL llega más adelante con datos que contradicen cambios manuales:

# Escenario:
# 1. Admin enrolló estudiante en "Curso X" (manual)
# 2. SIAL llega y dice que estudiante NO está en "Curso X"

# Comportamiento: SIAL gana
def sync_sial_overwrites_manual():
    """
    SIAL es fuente de verdad para datos de alumno.
    Si hay conflicto: SIAL GANA.
    """
    
    sial_data = get_from_sial(student_dni)
    # {'carreras': [{'nombre': 'Ingeniería'}], ...}
    
    # Buscar alumno
    student = Student.objects.get(dni=sial_data['dni'])
    
    # ACTUALIZAR con SIAL (aunque tenga cambios manuales)
    student.nombre = sial_data['nombre']
    student.facultad = sial_data['facultad']
    # ... etc
    student.save()
    
    # Si había cambios manuales en Moodle, se respetan
    # (no borramos, solo registramos conflicto)
    
    AuditLog.objects.create(
        student=student,
        action='sial_sync',
        status='success',
        extra_data={
            'note': 'Updated from SIAL (source of truth)',
            'conflicting_fields': []
        }
    )
```

---

### INVARIANTE 4: Sin Duplicaciones en Retry

```
∀ retry de tarea:
  - ANTES de hacer acción en Teams/Moodle → CHEQUEAR que no existe
  - Si existe → SKIP, no duplicar
  - Si no existe → crear
  - Si parcialmente existe → completar faltante
```

#### Implementación

```python
@shared_task(bind=True, max_retries=3)
def create_teams_account_task(self, student_id):
    """
    Crear cuenta en Teams.
    
    INVARIANTE 4: Si retry, chequear primero.
    """
    
    try:
        student = Student.objects.get(id=student_id)
        account_id = f"a{student.dni}"
        
        # ═══════════════════════════════════════════════════
        # PASO 1: CHEQUEAR EN TEAMS (no en BD, en Teams mismo)
        # ═══════════════════════════════════════════════════
        
        teams_service = TeamsService()
        
        # Buscar en Teams (¿Ya existe?)
        existing = teams_service.get_account(account_id)
        
        if existing:
            # YA EXISTE EN TEAMS
            logger.warning(f"Account already in Teams: {account_id}")
            
            # Actualizar BD (si no está sincronizada)
            StudentAccount.objects.get_or_create(
                student=student,
                platform='teams',
                defaults={
                    'account_id': account_id,
                    'status': 'active'
                }
            )
            
            AuditLog.objects.create(
                student=student,
                action='create_teams',
                status='skipped',
                error_type='ALREADY_EXISTS_TEAMS'
            )
            
            return {'status': 'skipped', 'reason': 'already_in_teams'}
        
        # ═══════════════════════════════════════════════════
        # PASO 2: Crear en Teams
        # ═══════════════════════════════════════════════════
        
        result = teams_service.create_account(
            account_id=account_id,
            email=student.email_personal
        )
        
        if not result['success']:
            raise Exception(result['error'])
        
        # ═══════════════════════════════════════════════════
        # PASO 3: Registrar en BD
        # ═══════════════════════════════════════════════════
        
        StudentAccount.objects.create(
            student=student,
            platform='teams',
            account_id=account_id,
            status='active'
        )
        
        return {'status': 'created'}
    
    except Exception as exc:
        logger.error(f"Failed: {exc}")
        raise self.retry(exc=exc, countdown=60)
```

**El key:** `teams_service.get_account(account_id)` chequea en Teams, no en BD.
Porque si Teams falla pero BD se guardó, el retry evita duplicar.

---

## PARTE 2: FAILURE MODES (Escenarios de Error)

### FAILURE 1: Teams responde lento

```
Problema: Teams API toma 30 segundos (vs normal 2s)

Solución:
1. Timeout en la request
2. Flag de "Teams lento"
3. Reintento exponencial
4. Si persiste, alertar a admin
```

#### Implementación

```python
# settings.py
TEAMS_REQUEST_TIMEOUT = 5  # segundos
TEAMS_SLOW_THRESHOLD = 3   # segundos (considerado "lento")
TEAMS_CIRCUIT_BREAKER_THRESHOLD = 10  # errores consecutivos

# services/teams_service.py
import requests
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class TeamsService:
    def __init__(self):
        self.session = requests.Session()
        self.circuit_breaker_open = False
        self.circuit_breaker_opened_at = None
        self.consecutive_errors = 0
    
    def is_circuit_open(self):
        """
        Circuit breaker: si Teams falla mucho, no insistir.
        Espera N minutos, intenta de nuevo.
        """
        if not self.circuit_breaker_open:
            return False
        
        # Si abrió hace más de 5 minutos, intentar cerrar
        elapsed = datetime.now() - self.circuit_breaker_opened_at
        if elapsed > timedelta(minutes=5):
            logger.info("Closing circuit breaker, trying Teams again")
            self.circuit_breaker_open = False
            self.consecutive_errors = 0
            return False
        
        return True
    
    def create_account(self, account_id, email):
        """
        Crear cuenta con timeout y monitoreo de lentitud.
        """
        
        # ═══════════════════════════════════════════════════
        # CIRCUIT BREAKER: Si Teams está caído, no insistir
        # ═══════════════════════════════════════════════════
        
        if self.is_circuit_open():
            logger.warning("Circuit breaker OPEN, Teams unavailable")
            raise Exception("Teams service unavailable, will retry later")
        
        try:
            # ═══════════════════════════════════════════════════
            # REQUEST CON TIMEOUT
            # ═══════════════════════════════════════════════════
            
            start_time = datetime.now()
            
            response = self.session.post(
                f"{TEAMS_GRAPH_API}/users",
                json={
                    'userPrincipalName': email,
                    'mailNickname': account_id,
                    'displayName': email.split('@')[0]
                },
                timeout=TEAMS_REQUEST_TIMEOUT  # ← TIMEOUT de 5 segundos
            )
            
            elapsed = (datetime.now() - start_time).total_seconds()
            
            # ═══════════════════════════════════════════════════
            # MONITOREO: Es lento?
            # ═══════════════════════════════════════════════════
            
            if elapsed > TEAMS_SLOW_THRESHOLD:
                logger.warning(f"Teams SLOW: {elapsed:.2f}s (threshold: {TEAMS_SLOW_THRESHOLD}s)")
                
                # Registrar en BD para análisis
                ServiceMetric.objects.create(
                    service='teams',
                    action='create_account',
                    response_time=elapsed,
                    status='slow'
                )
                
                # Si está muy lento, alertar a admin
                if elapsed > 10:
                    admin_alert(f"Teams very slow: {elapsed:.2f}s")
            
            # ═══════════════════════════════════════════════════
            # VALIDAR RESPUESTA
            # ═══════════════════════════════════════════════════
            
            if response.status_code == 201:
                # Éxito
                self.consecutive_errors = 0
                return {
                    'success': True,
                    'user_id': response.json()['id'],
                    'response_time': elapsed
                }
            else:
                raise Exception(f"Teams error: {response.status_code}")
        
        except requests.Timeout:
            logger.error(f"Teams TIMEOUT: request took > {TEAMS_REQUEST_TIMEOUT}s")
            self.consecutive_errors += 1
            
            if self.consecutive_errors >= TEAMS_CIRCUIT_BREAKER_THRESHOLD:
                logger.critical("Opening circuit breaker for Teams")
                self.circuit_breaker_open = True
                self.circuit_breaker_opened_at = datetime.now()
            
            raise Exception("Teams request timeout")
        
        except Exception as exc:
            logger.error(f"Teams request failed: {exc}")
            self.consecutive_errors += 1
            
            if self.consecutive_errors >= TEAMS_CIRCUIT_BREAKER_THRESHOLD:
                self.circuit_breaker_open = True
                self.circuit_breaker_opened_at = datetime.now()
            
            raise
```

#### En la tarea Celery

```python
@shared_task(bind=True, max_retries=3)
def create_teams_account_task(self, student_id):
    try:
        student = Student.objects.get(id=student_id)
        service = TeamsService()
        
        result = service.create_account(f"a{student.dni}", student.email_personal)
        
        if result['response_time'] > 5:
            logger.warning(f"Slow response, incrementing retry countdown")
            countdown = 120  # Esperar 2 minutos antes de reintentar
        else:
            countdown = 60   # Normal
        
        return result
    
    except Exception as exc:
        logger.error(f"Failed: {exc}")
        raise self.retry(exc=exc, countdown=countdown)
```

---

### FAILURE 2: Moodle cae 3 horas

```
Problema: Moodle no responde

Solución:
1. Detectar que está caído
2. Poner tarea en "pending" (no reintentar constantemente)
3. Alert a admin
4. Cuando Moodle vuelve, procesar pendientes
```

#### Implementación

```python
# models.py
class TaskQueue(models.Model):
    """
    Cola de tareas que no pudieron ejecutarse.
    Ejemplo: Moodle cayó, guardamos y reintentamos cuando vuelva.
    """
    
    STATUSES = [
        ('pending', 'Pendiente'),
        ('processing', 'Procesando'),
        ('completed', 'Completada'),
        ('failed', 'Falló permanentemente'),
        ('on_hold', 'En espera (servicio caído)'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    task_type = models.CharField(max_length=50)  # 'enroll_moodle', 'create_teams'
    status = models.CharField(max_length=20, choices=STATUSES)
    
    service_down = models.BooleanField(default=False)  # ¿Servicio caído?
    service_down_since = models.DateTimeField(null=True)
    
    celery_task_id = models.CharField(max_length=255, null=True)
    data = models.JSONField()  # Parámetros de la tarea
    
    attempts = models.IntegerField(default=0)
    max_attempts = models.IntegerField(default=3)
    
    error_message = models.TextField(null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True)

# services/moodle_service.py
import requests

class MoodleService:
    def __init__(self):
        self.is_healthy = True
    
    def health_check(self):
        """Verificar que Moodle esté disponible"""
        try:
            response = requests.get(
                f"{MOODLE_URL}/webservice/rest/server.php",
                params={'wsfunction': 'core_course_get_courses', 'moodlewsrestformat': 'json'},
                timeout=5
            )
            
            if response.status_code == 200:
                self.is_healthy = True
                return True
            else:
                self.is_healthy = False
                logger.critical(f"Moodle health check failed: {response.status_code}")
                return False
        
        except requests.Timeout:
            self.is_healthy = False
            logger.critical("Moodle health check TIMEOUT")
            return False
        
        except Exception as exc:
            self.is_healthy = False
            logger.critical(f"Moodle health check error: {exc}")
            return False
    
    def enroll(self, student, course_id):
        """
        Enrolar estudiante en curso.
        
        Si Moodle está caído:
        - NO reintentar constantemente
        - Poner en "on_hold"
        - Alertar a admin
        """
        
        if not self.health_check():
            # ← Moodle está caído
            logger.critical(f"Moodle is DOWN, queuing enrollment for later")
            
            # Guardar tarea para cuando Moodle vuelva
            TaskQueue.objects.create(
                student=student,
                task_type='enroll_moodle',
                status='on_hold',
                service_down=True,
                service_down_since=timezone.now(),
                data={
                    'course_id': course_id,
                    'student_id': str(student.id)
                }
            )
            
            # Alertar a admin
            admin_alert(
                subject="Moodle DOWN",
                message=f"Moodle no responde. {TaskQueue.objects.filter(status='on_hold').count()} tareas en cola."
            )
            
            raise ServiceUnavailable("Moodle is down")
        
        # Moodle está UP, hacer enrollment
        # ... código normal ...

# tasks/moodle_tasks.py
@shared_task(bind=True, max_retries=1)  # ← Max 1 reintento mientras está up
def enroll_moodle_task(self, student_id, course_id):
    """
    Enrolar en Moodle.
    
    Si falla porque Moodle está caído:
    - NO reintentar 100 veces
    - Guardar en TaskQueue
    - Esperar a que admin manualmente reactive
    """
    
    try:
        student = Student.objects.get(id=student_id)
        service = MoodleService()
        
        result = service.enroll(student, course_id)
        
        return {'status': 'enrolled'}
    
    except ServiceUnavailable as exc:
        # Moodle está caído
        
        # Registrar en TaskQueue (no en deadletter queue)
        task_queue = TaskQueue.objects.filter(
            student_id=student_id,
            task_type='enroll_moodle',
            status='on_hold'
        ).first()
        
        if task_queue:
            task_queue.attempts += 1
            task_queue.save()
        
        # Celery NO reintenta automáticamente
        # Admin verá en dashboard: "10 tareas en espera (Moodle caído)"
        
        logger.warning(f"Moodle down, task on hold: {student_id}")
        return {'status': 'on_hold', 'reason': 'moodle_down'}
    
    except Exception as exc:
        logger.error(f"Enrollment failed: {exc}")
        raise self.retry(exc=exc, countdown=60)

# management/commands/retry_moodle_tasks.py
from django.core.management.base import BaseCommand

class Command(BaseCommand):
    def handle(self, *args, **options):
        """
        Admin corre cuando Moodle vuelve:
        python manage.py retry_moodle_tasks
        """
        
        # Verificar que Moodle está UP
        service = MoodleService()
        if not service.health_check():
            print("❌ Moodle still down")
            return
        
        # Procesar tareas en espera
        pending = TaskQueue.objects.filter(
            status='on_hold',
            task_type='enroll_moodle'
        )
        
        for task in pending:
            print(f"Retrying: {task.student.dni} → {task.data['course_id']}")
            
            try:
                service.enroll(task.student, task.data['course_id'])
                task.status = 'completed'
                task.completed_at = timezone.now()
                task.save()
                print("  ✓ Success")
            except Exception as exc:
                task.status = 'failed'
                task.error_message = str(exc)
                task.attempts += 1
                task.save()
                print(f"  ✗ Failed: {exc}")
        
        print(f"Processed {pending.count()} tasks")
```

---

### FAILURE 3: Redis se reinicia

```
Problema: Redis cae, se reinicia

¿Se pierden tareas?
- NO si Redis está configurado con persistencia
- SÍ si Redis es en-memory sin persistencia

Solución: Usar AOF (Append-Only File)
```

#### Configuración

```bash
# /etc/redis/redis.conf

# Persistencia con AOF (Append-Only File)
appendonly yes
appendfsync everysec
dir /var/lib/redis

# O RDB (Snapshot)
save 900 1    # Guardar si 1+ cambios en 900s
save 300 10   # Guardar si 10+ cambios en 300s
```

#### Django settings

```python
# settings.py
CELERY_BROKER_URL = 'redis://localhost:6379/0?db=0'
CELERY_RESULT_BACKEND = 'redis://localhost:6379/1?db=1'

# Configurar Redis con persistencia
import redis

redis_client = redis.StrictRedis(
    host='localhost',
    port=6379,
    db=0,
    decode_responses=True
)

# Check persistencia
info = redis_client.info('persistence')
print(f"AOF enabled: {info['aof_enabled']}")
print(f"Last save: {info['rdb_last_save_time']}")
```

#### Si Redis cae completamente

```python
# tasks/student_process.py
@shared_task(bind=True, max_retries=3)
def process_student_complete(self, student_data):
    """
    Si Redis cae MIENTRAS esta tarea estaba encolada:
    - Cuando Redis vuelve, Celery reintenta
    - AuditLog registra que fue reintento
    """
    
    try:
        # ... hacer trabajo ...
        
        AuditLog.objects.create(
            student_id=student_data['student_id'],
            action='process_student_complete',
            status='success',
            extra_data={'celery_attempt': self.request.retries}
        )
    
    except Exception as exc:
        raise self.retry(exc=exc, countdown=60)
```

**Key:** Redis con AOF = tareas NO se pierden si se reinicia.

---

### FAILURE 4: Worker muere a mitad de task

```
Problema: Celery worker se cuelga/muere

Escenario:
1. Worker toma task_123
2. Empieza a crear en Teams
3. Worker muere
4. ¿Qué pasó? ¿Está creada en Teams? ¿En BD?

Solución: TIMEOUT + chequeo antes de crear
```

#### Implementación

```python
# settings.py
CELERY_TASK_TIME_LIMIT = 30 * 60  # 30 minutos (hard limit)
CELERY_TASK_SOFT_TIME_LIMIT = 25 * 60  # 25 minutos (aviso)

# tasks/student_process.py
@shared_task(bind=True, max_retries=3, time_limit=30*60, soft_time_limit=25*60)
def create_teams_account_task(self, student_id):
    """
    Si task toma más de 30 minutos:
    - Celery la mata automáticamente
    - Marca como RETRY en deadletter
    - Admin ve en Flower
    """
    
    try:
        student = Student.objects.get(id=student_id)
        
        # ═══════════════════════════════════════════════════
        # KEY: Chequear EN TEAMS si ya existe
        # (en caso de que worker haya muerto pero Teams OK)
        # ═══════════════════════════════════════════════════
        
        service = TeamsService()
        existing = service.get_account(f"a{student.dni}")
        
        if existing:
            logger.info(f"Account already in Teams (worker recovered)")
            
            # Sincronizar BD
            StudentAccount.objects.get_or_create(
                student=student,
                platform='teams',
                defaults={'account_id': existing['id'], 'status': 'active'}
            )
            
            return {'status': 'already_created'}
        
        # No existe, crear ahora
        result = service.create_account(f"a{student.dni}", student.email_personal)
        
        if result['success']:
            StudentAccount.objects.create(
                student=student,
                platform='teams',
                account_id=result['user_id'],
                status='active'
            )
            
            return result
        else:
            raise Exception(result['error'])
    
    except SoftTimeLimitExceeded:
        logger.warning(f"Soft time limit exceeded, preparing to timeout")
        # Chance de limpiar antes de hard kill
        # (no siempre funciona)
    
    except TimeLimitExceeded:
        logger.critical(f"Hard time limit, worker killed")
        AuditLog.objects.create(
            student_id=student_id,
            action='create_teams',
            status='timeout',
            error_type='TASK_TIMEOUT'
        )
        raise
    
    except Exception as exc:
        logger.error(f"Failed: {exc}")
        raise self.retry(exc=exc, countdown=60)
```

**Key:** Antes de crear → chequear si ya existe en Teams (por si worker murió después de crear).

---

### FAILURE 5: SIAL devuelve datos corruptos

```
Problema: SIAL devuelve estudiante sin email o DNI inválido

Solución: Validar datos ANTES de procesar
```

#### Validación

```python
from pydantic import BaseModel, ValidationError, EmailStr

# schemas.py
class SialStudentSchema(BaseModel):
    """
    Validar datos de SIAL antes de procesamiento.
    """
    
    nrodoc: str  # DNI
    nombre: str
    email: EmailStr  # ← Valida que sea email real
    
    class Config:
        validate_assignment = True
    
    @classmethod
    def from_sial(cls, data):
        """
        Crear instancia validada desde SIAL.
        Lanza ValueError si datos inválidos.
        """
        
        # Limpiar datos
        data['nrodoc'] = str(data.get('nrodoc', '')).strip()
        data['nombre'] = str(data.get('nombre', '')).strip()
        data['email'] = str(data.get('email', '')).strip().lower()
        
        # Validar
        if not data['nrodoc'] or len(data['nrodoc']) < 7:
            raise ValueError(f"Invalid DNI: {data['nrodoc']}")
        
        if not data['nombre']:
            raise ValueError("Empty nombre")
        
        if not data['email']:
            raise ValueError("Empty email")
        
        try:
            return cls(**data)
        except ValidationError as e:
            raise ValueError(f"Validation error: {e}")

# tasks/sial_sync.py
@shared_task(bind=True)
def sync_sial_task(self, min_date, max_date):
    """
    Sincronizar desde SIAL.
    
    Validar cada registro ANTES de procesar.
    """
    
    service = SialApiService()
    students_data = service.get_aspirantes(min_date, max_date)
    
    stats = {
        'valid': 0,
        'invalid': 0,
        'duplicated': 0,
    }
    
    for raw_data in students_data:
        try:
            # ═══════════════════════════════════════════════════
            # VALIDAR DATOS
            # ═══════════════════════════════════════════════════
            
            student_data = SialStudentSchema.from_sial(raw_data)
            
            # ═══════════════════════════════════════════════════
            # CHEQUEAR DUPLICADO
            # ═══════════════════════════════════════════════════
            
            existing = Student.objects.filter(dni=student_data.nrodoc).first()
            if existing:
                logger.info(f"Already exists: {student_data.nrodoc}")
                stats['duplicated'] += 1
                continue
            
            # ═══════════════════════════════════════════════════
            # ENCOLAR PARA PROCESAR
            # ═══════════════════════════════════════════════════
            
            process_student_task.delay(student_data.dict())
            stats['valid'] += 1
        
        except ValueError as e:
            logger.warning(f"Invalid data from SIAL: {raw_data} → {e}")
            
            # Registrar error
            CorruptDataLog.objects.create(
                source='sial',
                raw_data=raw_data,
                error=str(e)
            )
            
            stats['invalid'] += 1
            continue
        
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            stats['invalid'] += 1
    
    logger.info(f"SIAL sync stats: {stats}")
    
    return stats

# models.py
class CorruptDataLog(models.Model):
    """Registrar datos corruptos de SIAL"""
    
    source = models.CharField(max_length=20)  # 'sial', 'form'
    raw_data = models.JSONField()
    error = models.TextField()
    reviewed = models.BooleanField(default=False)
    admin_note = models.TextField(null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural = "Corrupt data logs"
```

**Resultado:** Datos inválidos se rechazan, se registran, admin los revisa.

---

## RESUMEN: MATRIZ DE RESILENCIA

| Failure | Detección | Solución | Registro |
|---------|-----------|----------|----------|
| **Teams lento** | Timeout + metricas | Circuit breaker | ServiceMetric |
| **Moodle caído** | Health check | TaskQueue on_hold | AuditLog |
| **Redis cae** | Celery reintenta | AOF persistence | Automático |
| **Worker muere** | Timeout + chequeo pre-create | Idempotencia | AuditLog |
| **SIAL corrupto** | Schema validation | Rechazar + log | CorruptDataLog |
| **Duplicado** | Chequear antes | SKIP + registro | AuditLog |
| **Suspensión** | Estado = suspendido | Reactivar si vuelve | AuditLog |
| **SIAL prioridad** | Validar source | SIAL always wins | AuditLog |

---

