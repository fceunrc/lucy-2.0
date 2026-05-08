# LUCY 2.0 - CONCURRENCIA, LOCKS Y CIRCUIT BREAKER

**Problema:** 2 workers procesan el mismo DNI simultáneamente.
Ambos leen "no existe" y crean cuenta duplicada.

**Solución:** Capas de protección (constraints, locks, circuit breaker).

---

## PARTE 1: EL PROBLEMA (Race Condition)

### Escenario: Dos workers, mismo DNI

```
WORKER A (Thread 1)              WORKER B (Thread 2)
─────────────────────────────────────────────────────

Check: "a12345678" existe?
  SELECT WHERE account_id='a12345678'
  Resultado: NULL ✗                    │
                                       │
                                       Check: "a12345678" existe?
                                         SELECT WHERE account_id='a12345678'
                                         Resultado: NULL ✗
                          
INSERT a12345678 en Teams
  Éxito en Teams Azure AD ✓
INSERT en BD StudentAccount
  Éxito en BD ✓                        │
                                       │
                                       INSERT a12345678 en Teams
                                         ERROR: Duplicate user ❌
                                       INSERT en BD StudentAccount
                                         Intenta insertar
                                         ¿UniqueConstraint lo bloquea?
                                         SÍ si está bien configurado ✓
                                         NO si no está ✗

RESULTADO:
- Si sin constraint: 2 cuentas en Teams (una baneada), 1 en BD
- Si con constraint: 1 en Teams, 1 en BD, 1 error de constraint ✓
```

---

## PARTE 2: CAPAS DE PROTECCIÓN

### CAPA 1: Unique Constraints (Base de datos)

```python
# models.py

class StudentAccount(models.Model):
    """
    CAPA 1: Única línea de defensa de BD.
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    student = models.OneToOneField(Student, on_delete=models.CASCADE)
    platform = models.CharField(max_length=20)
    account_id = models.CharField(max_length=255)  # Ej: 'a12345678'
    status = models.CharField(max_length=20)
    
    class Meta:
        # ═══════════════════════════════════════════════════════
        # CONSTRAINT 1: (student, platform) única
        # ═══════════════════════════════════════════════════════
        unique_together = [('student', 'platform')]
        
        # ═══════════════════════════════════════════════════════
        # CONSTRAINT 2: account_id única por plataforma
        # ═══════════════════════════════════════════════════════
        # (Un account_id no puede existir 2 veces)
        constraints = [
            models.UniqueConstraint(
                fields=['account_id', 'platform'],
                name='unique_account_per_platform'
            )
        ]

class Student(models.Model):
    """
    DNI es UNIQUE a nivel de tabla.
    """
    
    dni = models.CharField(max_length=20, unique=True)  # ← ÚNICA CONSTRAINT
    nombre = models.CharField(max_length=255)
    email_personal = models.EmailField()
    
    class Meta:
        # DNI NUNCA puede duplicarse
        constraints = [
            models.UniqueConstraint(
                fields=['dni'],
                name='unique_dni'
            )
        ]
```

**Pero:** Constraints NO previenen race conditions. Previenen inconsistencia.
Si 2 workers leen simultáneamente, ambos ven "no existe".

---

### CAPA 2: select_for_update() (Row-level locks)

```python
# tasks/sagas.py

from django.db import transaction

@shared_task(bind=True, max_retries=3)
def create_teams_account_task(self, student_id):
    """
    CAPA 2: Lock a nivel de fila.
    
    select_for_update() = "Dame esta fila y BLOQUEA para otros"
    Otros workers ESPERAN hasta que liberes.
    """
    
    try:
        # ═══════════════════════════════════════════════════════
        # LOCK: Obtener estudiante con lock exclusivo
        # ═══════════════════════════════════════════════════════
        
        with transaction.atomic():
            # Lock de lectura-escritura
            student = Student.objects.select_for_update().get(id=student_id)
            
            # Solo YO veo esta fila hasta que termino transacción.
            # Otros workers esperan aquí:
            # Student.objects.select_for_update().get(id=student_id)
            #   ↓
            # BLOQUEADO (esperando que yo libere)
            
            logger.info(f"[LOCK] Acquired lock for student {student.dni}")
            
            # ═══════════════════════════════════════════════════════
            # CHECK + CREATE (ATÓMICO)
            # ═══════════════════════════════════════════════════════
            
            # Check si ya existe (dentro del lock)
            existing = StudentAccount.objects.filter(
                student=student,
                platform='teams'
            ).first()
            
            if existing:
                logger.warning(f"Account already exists: {existing.account_id}")
                
                if existing.status == 'active':
                    return {'status': 'skipped', 'account_id': existing.account_id}
                elif existing.status == 'suspended':
                    # Reactivar
                    existing.status = 'active'
                    existing.save()
                    return {'status': 'reactivated', 'account_id': existing.account_id}
            
            # ═══════════════════════════════════════════════════════
            # CREAR EN TEAMS (Fuera del lock de BD, pero dentro transacción)
            # ═══════════════════════════════════════════════════════
            
            account_id = f"a{student.dni}"
            teams_service = TeamsService()
            
            result = teams_service.create_account(
                account_id=account_id,
                email=student.email_personal
            )
            
            if not result['success']:
                raise Exception(f"Teams API error: {result['error']}")
            
            # ═══════════════════════════════════════════════════════
            # GUARDAR EN BD (aún dentro de transacción atomic)
            # ═══════════════════════════════════════════════════════
            
            account = StudentAccount.objects.create(
                student=student,
                platform='teams',
                account_id=account_id,
                status='active'
            )
            
            logger.info(f"[LOCK] Created account: {account_id}, releasing lock")
            
            # Aquí se libera el lock (fin de transaction.atomic())
            
            return {'status': 'created', 'account_id': account_id}
    
    except IntegrityError as e:
        # ← Si 2 workers escaparon el lock (race), aquí lo atrapamos
        logger.critical(f"[RACE] Integrity error (race condition): {e}")
        
        AuditLog.objects.create(
            student_id=student_id,
            action='create_teams',
            status='race_condition_detected',
            error_type='INTEGRITY_ERROR',
            error_message=str(e)
        )
        
        # NO reintentar, alertar a admin
        raise
    
    except Exception as exc:
        logger.error(f"Failed: {exc}")
        raise self.retry(exc=exc, countdown=60)
```

**Key:** `select_for_update()` bloquea la fila. Otros workers ESPERAN.

---

### CAPA 3: Transaction Isolation Level

```python
# settings.py

# PostgreSQL
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'lucy',
        'ATOMIC_REQUESTS': True,  # ← Cada request es transacción
        'AUTOCOMMIT': False,
        'ISOLATION_LEVEL': 2,  # READ_COMMITTED (default)
        # Opciones: 0=AUTOCOMMIT, 1=READ_UNCOMMITTED, 2=READ_COMMITTED, 3=REPEATABLE_READ, 4=SERIALIZABLE
    }
}

# En tareas Celery, usar explícitamente:
from django.db import transaction

@shared_task
def mi_tarea():
    with transaction.atomic(using='default', durable=True):
        # Transacción SERIALIZABLE (máxima protección)
        # Si hay conflicto → falla y reintenta
        pass
```

**Niveles de aislamiento (PostgreSQL):**

```
AUTOCOMMIT (0)
  - Cada statement es automático
  - NO hay transacción
  - ¡DANGER! Inconsistencias
  
READ_UNCOMMITTED (1)
  - Puede leer datos no committeados
  - ¡DANGER!
  
READ_COMMITTED (2) ← DEFAULT
  - Solo lee datos committeados
  - Phantom reads posibles
  - Generalmente OK
  
REPEATABLE_READ (3)
  - No hay phantom reads
  - Mejor que READ_COMMITTED
  
SERIALIZABLE (4) ← MÁX PROTECCIÓN
  - Total aislamiento
  - Si hay conflicto → TransactionIntegrityError
  - Más lento
```

**Para LUCY:**

```python
# settings.py
DATABASES = {
    'default': {
        'ISOLATION_LEVEL': 3,  # REPEATABLE_READ (good balance)
    }
}
```

---

### CAPA 4: Optimistic Locking (Version field)

```python
# models.py

class StudentAccount(models.Model):
    """
    CAPA 4: Optimistic locking con version field.
    
    Si 2 workers modifican simultáneamente:
    Worker A: version=1 → version=2 ✓
    Worker B: version=1 → version=2 ✗ (version ya es 2)
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    student = models.OneToOneField(Student, on_delete=models.CASCADE)
    platform = models.CharField(max_length=20)
    account_id = models.CharField(max_length=255, unique=True)
    status = models.CharField(max_length=20)
    
    version = models.IntegerField(default=1)  # ← OPTIMISTIC LOCK
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = [('student', 'platform')]

# En la tarea:
@shared_task
def update_account_status(self, account_id, new_status):
    """
    Actualizar status de cuenta con optimistic locking.
    """
    
    try:
        account = StudentAccount.objects.get(account_id=account_id)
        current_version = account.version
        
        # Simular lógica lenta (donde podría pasar race)
        time.sleep(2)
        
        # Intentar actualizar SOLO si version no cambió
        updated = StudentAccount.objects.filter(
            account_id=account_id,
            version=current_version  # ← Check version
        ).update(
            status=new_status,
            version=current_version + 1
        )
        
        if updated == 0:
            # Nadie fue actualizado (version cambió)
            logger.warning(f"Optimistic lock failed, version mismatch")
            raise OptimisticLockError("Account was modified elsewhere")
        
        return {'status': 'updated'}
    
    except OptimisticLockError:
        logger.error("Optimistic lock conflict")
        raise self.retry(exc=exc, countdown=60)
```

---

## PARTE 3: CIRCUIT BREAKER (Estado de servicios)

### Patrón: Circuit Breaker

```
CLOSED (normal)   → OPEN (falla)   → HALF_OPEN (probando)   → CLOSED
     ✓                   ✗                      ?              ✓
```

```python
# services/base_service.py

from enum import Enum
from datetime import datetime, timedelta
import threading

class CircuitState(Enum):
    CLOSED = "closed"         # Normal, enviando requests
    OPEN = "open"            # Falló mucho, NO enviar
    HALF_OPEN = "half_open"  # Probando si se recuperó

class CircuitBreaker:
    """
    Circuit breaker para proteger llamadas a servicios externos.
    
    Si un servicio falla N veces → abrir circuito → esperar → probar.
    """
    
    def __init__(self, name, failure_threshold=5, reset_timeout=60):
        self.name = name
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.failure_threshold = failure_threshold
        self.reset_timeout = reset_timeout  # segundos
        self.last_failure_time = None
        self.lock = threading.RLock()
    
    def call(self, func, *args, **kwargs):
        """
        Ejecutar función con protección de circuit breaker.
        """
        
        with self.lock:
            # ═══════════════════════════════════════════════════════
            # ESTADO: OPEN (circuito abierto)
            # ═══════════════════════════════════════════════════════
            
            if self.state == CircuitState.OPEN:
                # ¿Pasó reset_timeout?
                if datetime.now() - self.last_failure_time > timedelta(seconds=self.reset_timeout):
                    # Intentar recuperación
                    logger.warning(f"[{self.name}] Circuit HALF_OPEN, testing")
                    self.state = CircuitState.HALF_OPEN
                else:
                    # Circuito aún abierto, NO intentar
                    raise CircuitBreakerOpen(
                        f"Circuit breaker OPEN for {self.name}, "
                        f"retry in {self.reset_timeout}s"
                    )
            
            # ═══════════════════════════════════════════════════════
            # EJECUTAR FUNCIÓN
            # ═══════════════════════════════════════════════════════
            
            try:
                result = func(*args, **kwargs)
                
                # ✓ Éxito
                if self.state == CircuitState.HALF_OPEN:
                    logger.info(f"[{self.name}] Circuit recovered, CLOSED")
                    self.state = CircuitState.CLOSED
                    self.failure_count = 0
                
                return result
            
            except Exception as exc:
                # ✗ Fallo
                self.failure_count += 1
                self.last_failure_time = datetime.now()
                
                logger.error(f"[{self.name}] Failure {self.failure_count}/{self.failure_threshold}")
                
                if self.failure_count >= self.failure_threshold:
                    logger.critical(f"[{self.name}] Circuit OPEN")
                    self.state = CircuitState.OPEN
                
                raise

# services/teams_service.py

class TeamsService:
    def __init__(self):
        self.breaker = CircuitBreaker(
            name='Teams API',
            failure_threshold=5,
            reset_timeout=60
        )
    
    def create_account(self, account_id, email):
        """
        Crear cuenta con circuit breaker.
        """
        
        def _request():
            response = requests.post(
                f"{TEAMS_GRAPH_API}/users",
                json={'userPrincipalName': email},
                timeout=5
            )
            
            if response.status_code != 201:
                raise TeamsAPIError(response.text)
            
            return response.json()
        
        # Ejecutar con protección
        result = self.breaker.call(_request)
        
        return {'success': True, 'user_id': result['id']}

# En tarea Celery:

@shared_task(bind=True, max_retries=3)
def create_teams_account_task(self, student_id):
    try:
        service = TeamsService()
        result = service.create_account(...)  # ← Circuit breaker aquí
        return result
    
    except CircuitBreakerOpen as exc:
        # Circuito abierto, esperar
        logger.warning(f"Circuit breaker open, retrying in 120s")
        raise self.retry(exc=exc, countdown=120)
    
    except Exception as exc:
        logger.error(f"Failed: {exc}")
        raise self.retry(exc=exc, countdown=60)
```

---

## PARTE 4: MONITOREO EN TIEMPO REAL

### Modelo de Métricas

```python
# models.py

class ServiceMetric(models.Model):
    """
    Registra métricas de cada llamada a servicios.
    """
    
    SERVICE_CHOICES = [
        ('teams', 'Microsoft Teams'),
        ('moodle', 'Moodle'),
        ('email', 'Email'),
    ]
    
    STATUS_CHOICES = [
        ('success', 'Éxito'),
        ('timeout', 'Timeout'),
        ('error', 'Error'),
        ('circuit_open', 'Circuit breaker abierto'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    service = models.CharField(max_length=50, choices=SERVICE_CHOICES)
    action = models.CharField(max_length=100)  # 'create_account', 'enroll', etc
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    response_time_ms = models.IntegerField()  # milisegundos
    
    error_type = models.CharField(max_length=50, null=True)  # 'Timeout', 'APIError'
    error_message = models.TextField(null=True)
    
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['service', 'timestamp']),
            models.Index(fields=['status', 'timestamp']),
        ]

class QueueStatus(models.Model):
    """
    Estado actual de la cola Celery.
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    
    queue_name = models.CharField(max_length=50)  # 'teams', 'moodle', 'email'
    
    pending_tasks = models.IntegerField(default=0)
    active_tasks = models.IntegerField(default=0)
    completed_tasks = models.IntegerField(default=0)
    failed_tasks = models.IntegerField(default=0)
    
    avg_processing_time_s = models.FloatField(default=0)
    
    updated_at = models.DateTimeField(auto_now=True)

class CircuitBreakerStatus(models.Model):
    """
    Estado actual de cada circuit breaker.
    """
    
    STATES = [
        ('closed', 'CLOSED (Normal)'),
        ('open', 'OPEN (Fallo)'),
        ('half_open', 'HALF_OPEN (Probando)'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    
    service = models.CharField(max_length=50, unique=True)  # 'teams', 'moodle'
    state = models.CharField(max_length=20, choices=STATES)
    
    failure_count = models.IntegerField(default=0)
    failure_threshold = models.IntegerField(default=5)
    
    last_failure_at = models.DateTimeField(null=True)
    reset_at = models.DateTimeField(null=True)
    
    updated_at = models.DateTimeField(auto_now=True)
```

---

### Vista de Monitoreo

```python
# views.py

from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.utils import timezone
from datetime import timedelta

@api_view(['GET'])
def system_health(request):
    """
    GET /api/health/
    
    Estado actual del sistema en tiempo real.
    """
    
    # ═══════════════════════════════════════════════════════
    # CIRCUIT BREAKER STATES
    # ═══════════════════════════════════════════════════════
    
    breakers = CircuitBreakerStatus.objects.all()
    breaker_data = {
        b.service: {
            'state': b.state,
            'failures': f"{b.failure_count}/{b.failure_threshold}",
            'last_failure': b.last_failure_at,
        }
        for b in breakers
    }
    
    # ═══════════════════════════════════════════════════════
    # QUEUE STATUS
    # ═══════════════════════════════════════════════════════
    
    queues = QueueStatus.objects.all()
    queue_data = {
        q.queue_name: {
            'pending': q.pending_tasks,
            'active': q.active_tasks,
            'completed': q.completed_tasks,
            'failed': q.failed_tasks,
            'avg_time': f"{q.avg_processing_time_s:.2f}s",
        }
        for q in queues
    }
    
    # ═══════════════════════════════════════════════════════
    # SERVICE METRICS (último 1 hora)
    # ═══════════════════════════════════════════════════════
    
    one_hour_ago = timezone.now() - timedelta(hours=1)
    metrics = ServiceMetric.objects.filter(timestamp__gte=one_hour_ago)
    
    metrics_by_service = {}
    for service in ['teams', 'moodle', 'email']:
        service_metrics = metrics.filter(service=service)
        
        total = service_metrics.count()
        success = service_metrics.filter(status='success').count()
        errors = service_metrics.filter(status__in=['error', 'timeout']).count()
        
        if total > 0:
            success_rate = (success / total) * 100
            avg_time = service_metrics.filter(status='success').aggregate(
                avg=models.Avg('response_time_ms')
            )['avg'] or 0
        else:
            success_rate = 0
            avg_time = 0
        
        metrics_by_service[service] = {
            'total_calls': total,
            'success': success,
            'errors': errors,
            'success_rate': f"{success_rate:.1f}%",
            'avg_response_time_ms': f"{avg_time:.0f}ms",
        }
    
    return Response({
        'timestamp': timezone.now(),
        'circuit_breakers': breaker_data,
        'queues': queue_data,
        'service_metrics': metrics_by_service,
        'overall_health': 'OK' if all(b['state'] == 'closed' for b in breaker_data.values()) else 'DEGRADED'
    })
```

---

### Dashboard JSON

```json
{
  "timestamp": "2026-02-28T10:30:45Z",
  "overall_health": "OK",
  
  "circuit_breakers": {
    "teams": {
      "state": "CLOSED",
      "failures": "0/5",
      "last_failure": null
    },
    "moodle": {
      "state": "OPEN",
      "failures": "5/5",
      "last_failure": "2026-02-28T10:25:30Z"
    },
    "email": {
      "state": "HALF_OPEN",
      "failures": "4/5",
      "last_failure": "2026-02-28T10:20:15Z"
    }
  },
  
  "queues": {
    "teams": {
      "pending": 45,
      "active": 10,
      "completed": 1245,
      "failed": 3,
      "avg_time": "2.3s"
    },
    "moodle": {
      "pending": 0,
      "active": 0,
      "completed": 987,
      "failed": 0,
      "avg_time": "1.5s"
    },
    "email": {
      "pending": 150,
      "active": 3,
      "completed": 1500,
      "failed": 50,
      "avg_time": "0.8s"
    }
  },
  
  "service_metrics": {
    "teams": {
      "total_calls": 1258,
      "success": 1245,
      "errors": 13,
      "success_rate": "99.0%",
      "avg_response_time_ms": "2340ms"
    },
    "moodle": {
      "total_calls": 987,
      "success": 987,
      "errors": 0,
      "success_rate": "100.0%",
      "avg_response_time_ms": "1520ms"
    },
    "email": {
      "total_calls": 1550,
      "success": 1500,
      "errors": 50,
      "success_rate": "96.8%",
      "avg_response_time_ms": "820ms"
    }
  }
}
```

---

## PARTE 5: LOGGING DISTRIBUIDO (Traceability)

### Trace ID (Request tracing)

```python
# middleware.py

import uuid
import logging
from django.utils.deprecation import MiddlewareMixin

class TraceIDMiddleware(MiddlewareMixin):
    """
    Agregar TRACE_ID a cada request.
    """
    
    def process_request(self, request):
        # Generar o extraer trace ID
        trace_id = request.headers.get('X-Trace-ID', str(uuid.uuid4()))
        request.trace_id = trace_id
        
        # Guardar en thread-local para logging
        import threading
        threading.local().trace_id = trace_id

# logging_filters.py

import logging
import threading

class TraceIDFilter(logging.Filter):
    def filter(self, record):
        trace_id = getattr(threading.local(), 'trace_id', 'no-trace')
        record.trace_id = trace_id
        return True

# settings.py

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'filters': {
        'trace_id': {
            '()': 'apps.logging_filters.TraceIDFilter',
        },
    },
    'formatters': {
        'verbose': {
            'format': '[{levelname}] {asctime} | trace_id={trace_id} | {name} | {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'DEBUG',
            'class': 'logging.FileHandler',
            'filename': 'lucy.log',
            'formatter': 'verbose',
            'filters': ['trace_id'],
        },
    },
    'loggers': {
        'apps': {
            'handlers': ['file'],
            'level': 'INFO',
            'propagate': True,
        },
    },
}

# En tareas Celery:

@shared_task
def create_teams_account_task(self, student_id, trace_id=None):
    # Trace ID viene del request
    threading.local().trace_id = trace_id or str(uuid.uuid4())
    
    logger.info(f"Starting for student {student_id}")
    # Output: [INFO] 2026-02-28 10:30:45,123 | trace_id=abc-123-def | apps.tasks | Starting for student ...
```

---

## PARTE 6: EJEMPLO COMPLETO (Todo junto)

```python
# tasks/sagas.py

@shared_task(bind=True, max_retries=3)
def create_teams_account_task(self, student_id, trace_id=None):
    """
    Tarea con todas las protecciones:
    1. select_for_update (lock de fila)
    2. Unique constraints (BD)
    3. Transaction isolation (REPEATABLE_READ)
    4. Circuit breaker (protección de servicio)
    5. Métricas (monitoreo)
    6. Trace ID (debugging)
    """
    
    import threading
    threading.local().trace_id = trace_id or str(uuid.uuid4())
    
    start_time = datetime.now()
    
    try:
        # ═══════════════════════════════════════════════════════
        # CAPA 1: LOCK DE FILA
        # ═══════════════════════════════════════════════════════
        
        with transaction.atomic(isolation_level=transaction.IsolationLevel.REPEATABLE_READ):
            student = Student.objects.select_for_update().get(id=student_id)
            
            # Check + Create (ATÓMICO)
            existing = StudentAccount.objects.filter(
                student=student,
                platform='teams'
            ).first()
            
            if existing and existing.status == 'active':
                logger.info(f"Already exists: {existing.account_id}")
                return {'status': 'skipped'}
            
            # ═══════════════════════════════════════════════════════
            # CAPA 4: CIRCUIT BREAKER
            # ═══════════════════════════════════════════════════════
            
            service = TeamsService()
            account_id = f"a{student.dni}"
            
            try:
                result = service.create_account(account_id, student.email_personal)
            except CircuitBreakerOpen as exc:
                raise self.retry(exc=exc, countdown=120)
            
            # ═══════════════════════════════════════════════════════
            # CAPA 2: UNIQUE CONSTRAINTS (BD guardará)
            # ═══════════════════════════════════════════════════════
            
            StudentAccount.objects.create(
                student=student,
                platform='teams',
                account_id=account_id,
                status='active'
            )
        
        # ═══════════════════════════════════════════════════════
        # MÉTRICAS
        # ═══════════════════════════════════════════════════════
        
        elapsed_ms = (datetime.now() - start_time).total_seconds() * 1000
        
        ServiceMetric.objects.create(
            service='teams',
            action='create_account',
            status='success',
            response_time_ms=int(elapsed_ms)
        )
        
        logger.info(f"✓ Created: {account_id} ({elapsed_ms:.0f}ms)")
        
        return {'status': 'created', 'account_id': account_id}
    
    except IntegrityError as e:
        logger.critical(f"Race condition detected: {e}")
        
        ServiceMetric.objects.create(
            service='teams',
            action='create_account',
            status='error',
            response_time_ms=int((datetime.now() - start_time).total_seconds() * 1000),
            error_type='IntegrityError'
        )
        
        raise
    
    except CircuitBreakerOpen as exc:
        elapsed_ms = (datetime.now() - start_time).total_seconds() * 1000
        
        ServiceMetric.objects.create(
            service='teams',
            action='create_account',
            status='circuit_open',
            response_time_ms=int(elapsed_ms)
        )
        
        raise self.retry(exc=exc, countdown=120)
    
    except Exception as exc:
        elapsed_ms = (datetime.now() - start_time).total_seconds() * 1000
        
        ServiceMetric.objects.create(
            service='teams',
            action='create_account',
            status='error',
            response_time_ms=int(elapsed_ms),
            error_type=exc.__class__.__name__,
            error_message=str(exc)
        )
        
        logger.error(f"Failed: {exc}")
        raise self.retry(exc=exc, countdown=60)
```

---

## RESUMEN: 4 CAPAS DE PROTECCIÓN

| Capa | Mecanismo | Qué Previene | Dónde |
|------|-----------|--------------|-------|
| **1** | Unique Constraints | Duplicados en BD | Base de datos |
| **2** | select_for_update() | Race conditions | Código (lock) |
| **3** | Transaction Isolation | Lecturas sucias | DB (isolation level) |
| **4** | Circuit Breaker | Cascada de fallos | Servicios externos |

---

## MONITOREO TIEMPO REAL

```
GET /api/health/ → JSON con:

- Circuit breaker states (OPEN/CLOSED/HALF_OPEN)
- Queue status (pending, active, completed, failed)
- Service metrics (success rate, response time)
- Overall health (OK / DEGRADED)
```

---

