# LUCY 2.0 - ARQUITECTURA HÍBRIDA (Django + Clean Architecture + CLI)

**Objetivo:** Lo mejor de todos los mundos sin romper diseño.

---

## PARTE 1: ESTRUCTURA DE CARPETAS

```
lucy/
├── manage.py                          # Django entry point
│
├── config/
│   ├── settings.py                    # Django settings
│   ├── urls.py                        # Django routes
│   ├── wsgi.py
│   └── celery.py                      # Celery config
│
├── apps/                              # Django apps (ORM + REST)
│   ├── __init__.py
│   ├── students/
│   │   ├── models.py                  # ← SOLO ORM (Student, StudentAccount)
│   │   ├── serializers.py             # ← REST serializers
│   │   ├── views.py                   # ← REST views (APIView, ViewSet)
│   │   ├── urls.py
│   │   ├── admin.py
│   │   └── migrations/
│   │
│   ├── audit/
│   │   ├── models.py                  # ← AuditLog, CorruptDataLog
│   │   ├── admin.py
│   │   └── migrations/
│   │
│   ├── monitoring/
│   │   ├── models.py                  # ← ServiceMetric, CircuitBreakerStatus
│   │   ├── views.py                   # ← /api/health/
│   │   ├── urls.py
│   │   └── migrations/
│   │
│   └── tasks/
│       ├── __init__.py
│       ├── celery_app.py              # ← Celery config local
│       └── sagas.py                   # ← Tareas Celery (ORQUESTACIÓN)
│
├── src/                               # Clases puras (sin Django)
│   ├── __init__.py
│   │
│   ├── domain/                        # Modelos de dominio (lógica pura)
│   │   ├── __init__.py
│   │   ├── student.py                 # Student (no ORM)
│   │   ├── account.py                 # Account (no ORM)
│   │   ├── saga.py                    # SagaState enum
│   │   └── exceptions.py              # Excepciones de dominio
│   │
│   ├── services/                      # Servicios externos (clases puras)
│   │   ├── __init__.py
│   │   ├── base.py                    # BaseService (circuit breaker, retry)
│   │   ├── teams.py                   # TeamsService
│   │   ├── moodle.py                  # MoodleService
│   │   ├── email.py                   # EmailService
│   │   └── sial.py                    # SialService
│   │
│   ├── repositories/                  # Acceso a datos (abstracción)
│   │   ├── __init__.py
│   │   ├── base.py                    # BaseRepository (interface)
│   │   ├── student_repository.py      # Implementación con Django ORM
│   │   └── audit_repository.py
│   │
│   ├── use_cases/                     # Orquestación (sin Django)
│   │   ├── __init__.py
│   │   ├── process_student.py         # Lógica de SAGA (pura)
│   │   ├── sync_sial.py
│   │   └── cleanup_sagas.py
│   │
│   ├── adapters/                      # Adaptadores (conexión con mundo real)
│   │   ├── __init__.py
│   │   ├── db.py                      # DB adapter (conexión a PostgreSQL)
│   │   ├── redis.py                   # Redis adapter (cache, queue)
│   │   ├── config.py                  # Config loader
│   │   └── logger.py                  # Logging setup
│   │
│   ├── cli/                           # Interfaz de línea de comandos
│   │   ├── __init__.py
│   │   ├── main.py                    # Entry point CLI
│   │   ├── commands/
│   │   │   ├── __init__.py
│   │   │   ├── student.py             # CLI: crear estudiante
│   │   │   ├── sync.py                # CLI: sincronizar SIAL
│   │   │   ├── health.py              # CLI: ver salud del sistema
│   │   │   └── cleanup.py             # CLI: limpiar SAGAs stale
│   │   └── outputs.py                 # Formatos de output (tabla, JSON)
│   │
│   └── tests/                         # Tests (unitarios, integración)
│       ├── __init__.py
│       ├── unit/
│       │   ├── test_teams_service.py
│       │   ├── test_saga_logic.py
│       │   └── test_circuit_breaker.py
│       ├── integration/
│       │   ├── test_full_saga.py
│       │   └── test_concurrency.py
│       └── fixtures/
│           └── sample_data.py
│
├── docker/                            # Docker configs
│   ├── Dockerfile
│   ├── docker-compose.yml
│   └── .env.example
│
├── scripts/
│   ├── setup.sh                       # Setup inicial
│   ├── migrate.sh                     # Migraciones Django
│   ├── run_celery.sh                  # Inicia Celery workers
│   └── run_flower.sh                  # Inicia Flower monitoring
│
├── requirements.txt
├── .env.example
├── README.md
└── pytest.ini
```

---

## PARTE 2: PRINCIPIOS DE DISEÑO

### 🎯 Separación de Responsabilidades

```
┌─────────────────────────────────────────────────────────────┐
│ PRESENTACIÓN (Views, CLI, REST)                             │
│ ├─ apps/students/views.py (Django REST)                    │
│ └─ src/cli/commands/ (CLI)                                  │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│ ORQUESTACIÓN (Use Cases, Tareas Celery)                     │
│ ├─ src/use_cases/process_student.py (lógica pura)          │
│ └─ apps/tasks/sagas.py (Celery orchestration)              │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│ DOMINIO (Business Logic, Entidades)                         │
│ ├─ src/domain/saga.py (enum, estados)                      │
│ ├─ src/domain/student.py (entidad pura)                    │
│ └─ src/domain/exceptions.py                                │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│ SERVICIOS (Teams, Moodle, Email)                            │
│ ├─ src/services/teams.py (clase pura)                      │
│ ├─ src/services/base.py (circuit breaker, retry)           │
│ └─ src/services/moodle.py                                  │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│ REPOSITORIOS (Abstracción de datos)                         │
│ ├─ src/repositories/student_repository.py (interface)      │
│ └─ apps/students/models.py (implementación con Django ORM) │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│ ADAPTADORES (Conexión a mundo real)                         │
│ ├─ src/adapters/db.py (PostgreSQL)                         │
│ ├─ src/adapters/redis.py (Redis)                           │
│ └─ src/adapters/logger.py (Logging)                        │
└─────────────────────────────────────────────────────────────┘
```

### ✅ Reglas de Dependencias

```
NUNCA:
  ❌ Domain depende de Services
  ❌ Domain depende de Repositories
  ❌ UseCase depende de Django
  ❌ Services dependen de ORM

SIEMPRE:
  ✓ Services dependen de Domain (excepciones, modelos)
  ✓ UseCases dependen de Services y Repositories (inyección)
  ✓ Repositories implementan interfaces de Domain
  ✓ Django/Celery orquestan (no contienen lógica)
```

---

## PARTE 3: ARCHIVOS CLAVE

### `src/domain/student.py` (Modelo puro, sin BD)

```python
"""
Modelos de dominio: sin ORM, sin Django, lógica pura.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional
from datetime import datetime

class StudentStatus(Enum):
    ASPIRANTE = "aspirante"
    ALUMNO = "alumno"
    SUSPENDIDO = "suspendido"
    ELIMINADO = "eliminado"

@dataclass
class Student:
    """
    Entidad de dominio: Estudiante.
    
    NO tiene referencias a Django, BD, o servicios.
    Pure business logic.
    """
    
    id: str
    dni: str
    nombre: str
    email_personal: str
    status: StudentStatus = StudentStatus.ALUMNO
    source: str = "manual"
    created_at: Optional[datetime] = None
    
    def validate(self):
        """Validaciones de dominio"""
        if not self.dni or len(self.dni) < 7:
            raise ValueError(f"Invalid DNI: {self.dni}")
        
        if not self.nombre or len(self.nombre) < 2:
            raise ValueError(f"Invalid nombre: {self.nombre}")
        
        if '@' not in self.email_personal:
            raise ValueError(f"Invalid email: {self.email_personal}")
    
    def is_active(self) -> bool:
        return self.status == StudentStatus.ALUMNO
    
    def can_be_reactivated(self) -> bool:
        return self.status == StudentStatus.SUSPENDIDO

@dataclass
class StudentAccount:
    """Account en servicio externo (Teams, Moodle)"""
    
    id: str
    student_id: str
    platform: str  # 'teams', 'moodle'
    account_id: str  # 'a12345678'
    status: str  # 'active', 'suspended'
    created_at: Optional[datetime] = None
```

### `src/domain/saga.py` (SAGA estados puros)

```python
"""
SAGA Pattern: Estados y lógica de transacciones distribuidas.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, Dict, Any
from datetime import datetime

class SagaState(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    PARTIALLY_COMPLETED = "partially_completed"
    FAILED = "failed"
    COMPENSATING = "compensating"

class ServiceState(Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    COMPENSATING = "compensating"
    COMPENSATED = "compensated"

@dataclass
class SagaStateData:
    """
    Estado de una SAGA.
    
    Lógica pura, sin BD.
    """
    
    saga_id: str
    student_id: str
    saga_state: SagaState = SagaState.PENDING
    
    # Estados de cada paso
    teams_state: ServiceState = ServiceState.PENDING
    moodle_state: ServiceState = ServiceState.PENDING
    email_state: ServiceState = ServiceState.PENDING
    
    # Detalles
    teams_result: Optional[Dict[str, Any]] = None
    teams_error: Optional[str] = None
    
    moodle_result: Optional[Dict[str, Any]] = None
    moodle_error: Optional[str] = None
    
    email_result: Optional[Dict[str, Any]] = None
    email_error: Optional[str] = None
    
    created_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    
    def mark_teams_success(self, result: Dict[str, Any]):
        """Transición de estado: Teams éxito"""
        self.teams_state = ServiceState.SUCCESS
        self.teams_result = result
    
    def mark_teams_failed(self, error: str):
        """Transición de estado: Teams falló"""
        self.teams_state = ServiceState.FAILED
        self.teams_error = error
        self.saga_state = SagaState.FAILED
    
    def can_proceed_to_moodle(self) -> bool:
        """¿Puedo ir a Moodle?"""
        return self.teams_state == ServiceState.SUCCESS
    
    def should_compensate(self) -> bool:
        """¿Debo hacer rollback?"""
        return (
            self.teams_state == ServiceState.SUCCESS and
            (self.moodle_state == ServiceState.FAILED or
             self.email_state == ServiceState.FAILED)
        )
```

### `src/services/base.py` (Servicio base con circuit breaker)

```python
"""
BaseService: Circuit breaker, retry, métricas.

Todos los servicios heredan de esta clase.
"""

import requests
import time
from enum import Enum
from datetime import datetime, timedelta
from typing import Callable, Any
import logging

logger = logging.getLogger(__name__)

class CircuitState(Enum):
    CLOSED = "closed"       # Normal
    OPEN = "open"          # Fallo, no intentar
    HALF_OPEN = "half_open"  # Probando recuperación

class CircuitBreakerError(Exception):
    """Circuito abierto, servicio no disponible"""
    pass

class BaseService:
    """
    Clase base para todos los servicios externos.
    
    Proporciona:
    - Circuit breaker
    - Retry automático
    - Métricas (response time)
    - Logging
    """
    
    def __init__(
        self,
        name: str,
        failure_threshold: int = 5,
        reset_timeout: int = 60,
        request_timeout: int = 5,
    ):
        self.name = name
        self.failure_threshold = failure_threshold
        self.reset_timeout = reset_timeout
        self.request_timeout = request_timeout
        
        # Circuit breaker
        self.circuit_state = CircuitState.CLOSED
        self.failure_count = 0
        self.last_failure_time = None
    
    def call(self, func: Callable, *args, **kwargs) -> Any:
        """
        Ejecutar función con protección de circuit breaker.
        
        Uso:
            result = self.call(self._create_account, account_id, email)
        """
        
        # ═══════════════════════════════════════════════════════
        # CIRCUIT BREAKER OPEN?
        # ═══════════════════════════════════════════════════════
        
        if self.circuit_state == CircuitState.OPEN:
            elapsed = datetime.now() - self.last_failure_time
            
            if elapsed > timedelta(seconds=self.reset_timeout):
                logger.info(f"[{self.name}] Circuit HALF_OPEN, testing...")
                self.circuit_state = CircuitState.HALF_OPEN
            else:
                raise CircuitBreakerError(
                    f"{self.name} circuit breaker OPEN, "
                    f"retry in {self.reset_timeout}s"
                )
        
        # ═══════════════════════════════════════════════════════
        # EJECUTAR
        # ═══════════════════════════════════════════════════════
        
        start_time = datetime.now()
        
        try:
            result = func(*args, **kwargs)
            
            # ✓ Éxito
            elapsed_ms = (datetime.now() - start_time).total_seconds() * 1000
            
            if self.circuit_state == CircuitState.HALF_OPEN:
                logger.info(f"[{self.name}] Circuit recovered, CLOSED")
                self.circuit_state = CircuitState.CLOSED
                self.failure_count = 0
            
            logger.info(f"[{self.name}] ✓ Success ({elapsed_ms:.0f}ms)")
            
            return result
        
        except Exception as exc:
            # ✗ Fallo
            elapsed_ms = (datetime.now() - start_time).total_seconds() * 1000
            
            self.failure_count += 1
            self.last_failure_time = datetime.now()
            
            logger.error(
                f"[{self.name}] Failure {self.failure_count}/{self.failure_threshold}: {exc}"
            )
            
            if self.failure_count >= self.failure_threshold:
                logger.critical(f"[{self.name}] Circuit OPEN")
                self.circuit_state = CircuitState.OPEN
            
            raise
```

### `src/services/teams.py` (Teams service - puro)

```python
"""
Teams API service: sin Django, sin ORM.

Inyectar dependencias (config, http_client) en __init__.
"""

import requests
from typing import Dict, Any
import logging

from .base import BaseService

logger = logging.getLogger(__name__)

class TeamsServiceError(Exception):
    """Error específico de Teams API"""
    pass

class TeamsService(BaseService):
    """
    Servicio para crear/gestionar cuentas en Microsoft Teams.
    
    Inyección de dependencias:
        config: Dict con TEAMS_GRAPH_API, tokens, etc
    """
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(
            name='Teams API',
            failure_threshold=config.get('failure_threshold', 5),
            reset_timeout=config.get('reset_timeout', 60),
            request_timeout=config.get('request_timeout', 5),
        )
        
        self.graph_api_url = config['graph_api_url']
        self.token = config['token']
        self.headers = {
            'Authorization': f'Bearer {self.token}',
            'Content-Type': 'application/json',
        }
    
    def create_account(self, account_id: str, email: str) -> Dict[str, Any]:
        """
        Crear cuenta en Teams.
        
        Args:
            account_id: 'a12345678'
            email: 'juan@unrc.edu.ar'
        
        Returns:
            {'success': True, 'user_id': '...', 'account_id': '...'}
        """
        
        def _request():
            response = requests.post(
                f"{self.graph_api_url}/users",
                json={
                    'userPrincipalName': email,
                    'mailNickname': account_id,
                    'displayName': email.split('@')[0],
                },
                headers=self.headers,
                timeout=self.request_timeout,
            )
            
            if response.status_code != 201:
                raise TeamsServiceError(
                    f"Teams API returned {response.status_code}: {response.text}"
                )
            
            return response.json()
        
        result = self.call(_request)
        
        return {
            'success': True,
            'user_id': result['id'],
            'account_id': account_id,
            'email': email,
        }
    
    def get_account(self, account_id: str) -> Dict[str, Any] | None:
        """Obtener cuenta (¿ya existe?)"""
        
        def _request():
            response = requests.get(
                f"{self.graph_api_url}/users?$filter=mailNickname eq '{account_id}'",
                headers=self.headers,
                timeout=self.request_timeout,
            )
            
            if response.status_code != 200:
                raise TeamsServiceError(response.text)
            
            data = response.json()
            return data.get('value', [{}])[0] if data.get('value') else None
        
        try:
            return self.call(_request)
        except Exception:
            return None
    
    def deactivate_account(self, account_id: str) -> Dict[str, Any]:
        """Desactivar cuenta (compensación)"""
        
        def _request():
            response = requests.patch(
                f"{self.graph_api_url}/users/{account_id}",
                json={'accountEnabled': False},
                headers=self.headers,
                timeout=self.request_timeout,
            )
            
            if response.status_code != 204:
                raise TeamsServiceError(response.text)
            
            return {}
        
        result = self.call(_request)
        
        return {'success': True, 'account_id': account_id}
```

### `src/use_cases/process_student.py` (Use case puro, sin Django)

```python
"""
Lógica de SAGA: orquestación pura (sin Django, sin BD directa).

Inyectar servicios y repositorios como dependencias.
"""

from typing import Dict, Any
import logging

from src.domain.student import Student
from src.domain.saga import SagaStateData, SagaState, ServiceState
from src.services.teams import TeamsService
from src.services.moodle import MoodleService
from src.services.email import EmailService
from src.repositories.student_repository import StudentRepository
from src.repositories.audit_repository import AuditRepository

logger = logging.getLogger(__name__)

class ProcessStudentUseCase:
    """
    Caso de uso: Procesar estudiante (crear en Teams, Moodle, Email).
    
    Inyección de dependencias:
        teams_service: TeamsService
        moodle_service: MoodleService
        email_service: EmailService
        student_repo: StudentRepository
        audit_repo: AuditRepository
    """
    
    def __init__(
        self,
        teams_service: TeamsService,
        moodle_service: MoodleService,
        email_service: EmailService,
        student_repo: StudentRepository,
        audit_repo: AuditRepository,
    ):
        self.teams = teams_service
        self.moodle = moodle_service
        self.email = email_service
        self.student_repo = student_repo
        self.audit_repo = audit_repo
    
    def execute(self, student_id: str) -> Dict[str, Any]:
        """
        Ejecutar SAGA completa.
        
        Flujo:
        1. Obtener estudiante
        2. Crear SAGA state
        3. Paso 1: Teams
        4. Paso 2: Moodle (si Teams OK)
        5. Paso 3: Email (si Moodle OK)
        6. Compensar si falla en mitad
        """
        
        # ═══════════════════════════════════════════════════════
        # INICIALIZAR SAGA
        # ═══════════════════════════════════════════════════════
        
        student = self.student_repo.get_by_id(student_id)
        if not student:
            raise ValueError(f"Student {student_id} not found")
        
        saga = SagaStateData(
            saga_id=self._generate_saga_id(),
            student_id=str(student.id),
        )
        
        logger.info(f"[SAGA {saga.saga_id}] Starting for {student.dni}")
        
        # ═══════════════════════════════════════════════════════
        # PASO 1: TEAMS
        # ═══════════════════════════════════════════════════════
        
        try:
            logger.info(f"[SAGA] Step 1/3: Teams")
            saga.teams_state = ServiceState.RUNNING
            
            account_id = f"a{student.dni}"
            result = self.teams.create_account(account_id, student.email_personal)
            
            saga.mark_teams_success(result)
            logger.info(f"[SAGA] ✓ Teams OK: {account_id}")
        
        except Exception as exc:
            logger.error(f"[SAGA] ✗ Teams FAILED: {exc}")
            saga.mark_teams_failed(str(exc))
            
            # Teams falló en paso 1 → sin compensación
            self.audit_repo.log_saga_failure(saga, 'teams', str(exc))
            
            return {
                'saga_id': saga.saga_id,
                'status': 'failed',
                'failed_at': 'teams',
                'error': str(exc),
            }
        
        # ═══════════════════════════════════════════════════════
        # PASO 2: MOODLE
        # ═══════════════════════════════════════════════════════
        
        try:
            logger.info(f"[SAGA] Step 2/3: Moodle")
            saga.moodle_state = ServiceState.RUNNING
            
            account = self.student_repo.get_account(student_id, 'teams')
            result = self.moodle.enroll(student, account.account_id)
            
            saga.moodle_state = ServiceState.SUCCESS
            saga.moodle_result = result
            logger.info(f"[SAGA] ✓ Moodle OK")
        
        except Exception as exc:
            logger.error(f"[SAGA] ✗ Moodle FAILED: {exc}")
            saga.moodle_state = ServiceState.FAILED
            saga.moodle_error = str(exc)
            saga.saga_state = SagaState.COMPENSATING
            
            # ═══════════════════════════════════════════════════════
            # COMPENSAR: Desactivar Teams
            # ═══════════════════════════════════════════════════════
            
            logger.warning(f"[SAGA] Starting COMPENSATION")
            
            try:
                account = self.student_repo.get_account(student_id, 'teams')
                self.teams.deactivate_account(account.account_id)
                
                saga.saga_state = SagaState.FAILED
                self.audit_repo.log_saga_compensation(saga, 'teams', 'success')
                logger.info(f"[SAGA] ✓ Compensation OK")
            
            except Exception as comp_exc:
                logger.critical(f"[SAGA] ✗ Compensation FAILED: {comp_exc}")
                saga.saga_state = SagaState.FAILED
                self.audit_repo.log_saga_compensation(saga, 'teams', 'failed', str(comp_exc))
            
            return {
                'saga_id': saga.saga_id,
                'status': 'failed',
                'failed_at': 'moodle',
                'error': str(exc),
                'compensation': 'teams_deactivated',
            }
        
        # ═══════════════════════════════════════════════════════
        # PASO 3: EMAIL
        # ═══════════════════════════════════════════════════════
        
        try:
            logger.info(f"[SAGA] Step 3/3: Email")
            saga.email_state = ServiceState.RUNNING
            
            result = self.email.send_credentials(
                student,
                account.account_id,
                saga.moodle_result.get('courses', [])
            )
            
            saga.email_state = ServiceState.SUCCESS
            saga.email_result = result
            saga.saga_state = SagaState.COMPLETED
            
            logger.info(f"[SAGA] ✓ Email OK")
        
        except Exception as exc:
            logger.warning(f"[SAGA] ⚠ Email FAILED (non-critical): {exc}")
            saga.email_state = ServiceState.FAILED
            saga.email_error = str(exc)
            saga.saga_state = SagaState.PARTIALLY_COMPLETED
            # Email falla pero no compensamos
        
        # ═══════════════════════════════════════════════════════
        # SAGA COMPLETADA
        # ═══════════════════════════════════════════════════════
        
        logger.info(f"[SAGA {saga.saga_id}] COMPLETED (state={saga.saga_state.value})")
        
        self.audit_repo.log_saga_success(saga)
        
        return {
            'saga_id': saga.saga_id,
            'status': saga.saga_state.value,
            'teams': saga.teams_state.value,
            'moodle': saga.moodle_state.value,
            'email': saga.email_state.value,
        }
    
    def _generate_saga_id(self) -> str:
        import uuid
        return str(uuid.uuid4())
```

### `src/repositories/student_repository.py` (Abstracción de datos)

```python
"""
Repository: Abstracción de datos (interface).

Implementación usa Django ORM, pero la interfaz es independiente.
"""

from abc import ABC, abstractmethod
from typing import Optional
from src.domain.student import Student, StudentAccount

class StudentRepository(ABC):
    """Interface para acceso a datos de estudiantes"""
    
    @abstractmethod
    def get_by_id(self, student_id: str) -> Optional[Student]:
        """Obtener estudiante por ID"""
        pass
    
    @abstractmethod
    def get_by_dni(self, dni: str) -> Optional[Student]:
        """Obtener estudiante por DNI"""
        pass
    
    @abstractmethod
    def create(self, student: Student) -> Student:
        """Crear estudiante"""
        pass
    
    @abstractmethod
    def get_account(self, student_id: str, platform: str) -> Optional[StudentAccount]:
        """Obtener account en plataforma"""
        pass
    
    @abstractmethod
    def create_account(self, account: StudentAccount) -> StudentAccount:
        """Crear account"""
        pass
    
    @abstractmethod
    def update_account_status(self, account_id: str, status: str):
        """Actualizar estado de account"""
        pass

# ═══════════════════════════════════════════════════════════════════════════════
# IMPLEMENTACIÓN CON DJANGO ORM
# ═══════════════════════════════════════════════════════════════════════════════

class DjangoStudentRepository(StudentRepository):
    """Implementación usando Django ORM"""
    
    def get_by_id(self, student_id: str) -> Optional[Student]:
        from apps.students.models import Student as DjangoStudent
        
        try:
            django_student = DjangoStudent.objects.select_for_update().get(id=student_id)
            return self._to_domain(django_student)
        except DjangoStudent.DoesNotExist:
            return None
    
    def get_by_dni(self, dni: str) -> Optional[Student]:
        from apps.students.models import Student as DjangoStudent
        
        try:
            django_student = DjangoStudent.objects.select_for_update().get(dni=dni)
            return self._to_domain(django_student)
        except DjangoStudent.DoesNotExist:
            return None
    
    def create(self, student: Student) -> Student:
        from apps.students.models import Student as DjangoStudent
        
        student.validate()
        
        django_student = DjangoStudent.objects.create(
            id=student.id,
            dni=student.dni,
            nombre=student.nombre,
            email_personal=student.email_personal,
            status=student.status.value,
            source=student.source,
        )
        
        return self._to_domain(django_student)
    
    def get_account(self, student_id: str, platform: str) -> Optional[StudentAccount]:
        from apps.students.models import StudentAccount as DjangoAccount
        
        try:
            django_account = DjangoAccount.objects.get(
                student_id=student_id,
                platform=platform
            )
            return self._account_to_domain(django_account)
        except DjangoAccount.DoesNotExist:
            return None
    
    def _to_domain(self, django_obj) -> Student:
        """Convertir Django model a domain model"""
        from src.domain.student import StudentStatus
        
        return Student(
            id=str(django_obj.id),
            dni=django_obj.dni,
            nombre=django_obj.nombre,
            email_personal=django_obj.email_personal,
            status=StudentStatus(django_obj.status),
            source=django_obj.source,
            created_at=django_obj.created_at,
        )
    
    def _account_to_domain(self, django_obj) -> StudentAccount:
        return StudentAccount(
            id=str(django_obj.id),
            student_id=str(django_obj.student_id),
            platform=django_obj.platform,
            account_id=django_obj.account_id,
            status=django_obj.status,
            created_at=django_obj.created_at,
        )
```

### `apps/tasks/sagas.py` (Celery task - orquestación Django)

```python
"""
Tarea Celery: ORQUESTACIÓN.

Obtiene dependencias (servicios, repos) y ejecuta use case.
"""

from celery import shared_task
from django.conf import settings
from django.db import transaction

from src.use_cases.process_student import ProcessStudentUseCase
from src.repositories.student_repository import DjangoStudentRepository
from src.repositories.audit_repository import DjangoAuditRepository
from src.services.teams import TeamsService
from src.services.moodle import MoodleService
from src.services.email import EmailService
import logging

logger = logging.getLogger(__name__)

@shared_task(bind=True, max_retries=3, queue='default')
def process_student_saga_task(self, student_id: str):
    """
    Tarea Celery: orquestar SAGA.
    
    1. Inyectar dependencias
    2. Ejecutar use case
    3. Manejar errores
    """
    
    try:
        # ═══════════════════════════════════════════════════════
        # INYECTAR DEPENDENCIAS
        # ═══════════════════════════════════════════════════════
        
        teams_service = TeamsService(settings.TEAMS_CONFIG)
        moodle_service = MoodleService(settings.MOODLE_CONFIG)
        email_service = EmailService(settings.EMAIL_CONFIG)
        
        student_repo = DjangoStudentRepository()
        audit_repo = DjangoAuditRepository()
        
        # ═══════════════════════════════════════════════════════
        # EJECUTAR USE CASE
        # ═══════════════════════════════════════════════════════
        
        use_case = ProcessStudentUseCase(
            teams_service=teams_service,
            moodle_service=moodle_service,
            email_service=email_service,
            student_repo=student_repo,
            audit_repo=audit_repo,
        )
        
        with transaction.atomic():
            result = use_case.execute(student_id)
        
        logger.info(f"✓ SAGA completed: {result}")
        
        return result
    
    except Exception as exc:
        logger.error(f"✗ SAGA failed: {exc}")
        raise self.retry(exc=exc, countdown=60)
```

### `src/cli/commands/student.py` (CLI - sin Django)

```python
"""
CLI: Crear estudiante.

Se ejecuta directamente, sin Django runserver.

    python src/cli/main.py student create --dni 12345678 --nombre "Juan"
"""

from typing import Optional
import logging

from src.adapters.config import ConfigLoader
from src.repositories.student_repository import DjangoStudentRepository
from src.services.teams import TeamsService
from src.use_cases.process_student import ProcessStudentUseCase

logger = logging.getLogger(__name__)

def create_student(
    dni: str,
    nombre: str,
    email: str,
    output: str = "table",
):
    """
    Crear estudiante desde CLI.
    
    Flujo:
    1. Cargar config
    2. Inyectar dependencias
    3. Ejecutar use case
    4. Mostrar resultado
    """
    
    # ═══════════════════════════════════════════════════════
    # CARGAR CONFIG
    # ═══════════════════════════════════════════════════════
    
    config = ConfigLoader.load()
    
    # ═══════════════════════════════════════════════════════
    # INYECTAR DEPENDENCIAS
    # ═══════════════════════════════════════════════════════
    
    teams_service = TeamsService(config['teams'])
    moodle_service = MoodleService(config['moodle'])
    email_service = EmailService(config['email'])
    
    student_repo = DjangoStudentRepository()
    audit_repo = DjangoAuditRepository()
    
    # ═══════════════════════════════════════════════════════
    # EJECUTAR USE CASE
    # ═══════════════════════════════════════════════════════
    
    use_case = ProcessStudentUseCase(
        teams_service=teams_service,
        moodle_service=moodle_service,
        email_service=email_service,
        student_repo=student_repo,
        audit_repo=audit_repo,
    )
    
    try:
        # Crear estudiante
        from src.domain.student import Student, StudentStatus
        
        student = Student(
            id=generate_uuid(),
            dni=dni,
            nombre=nombre,
            email_personal=email,
            status=StudentStatus.ALUMNO,
        )
        
        student_repo.create(student)
        
        # Ejecutar SAGA
        result = use_case.execute(str(student.id))
        
        # ═══════════════════════════════════════════════════════
        # MOSTRAR RESULTADO
        # ═══════════════════════════════════════════════════════
        
        from src.cli.outputs import print_saga_result
        
        print_saga_result(result, output=output)
        
        return result
    
    except Exception as exc:
        print(f"✗ Error: {exc}")
        return None
```

### `src/cli/main.py` (CLI entry point)

```python
"""
CLI: Entry point.

Uso:
    python src/cli/main.py student create --dni 12345678 --nombre "Juan"
    python src/cli/main.py sync sial
    python src/cli/main.py health
"""

import click
import logging
from src.adapters.logger import setup_logging

# Setup logging
setup_logging()

@click.group()
def cli():
    """LUCY 2.0 CLI"""
    pass

# ═══════════════════════════════════════════════════════════════════════════════
# STUDENT COMMANDS
# ═══════════════════════════════════════════════════════════════════════════════

@cli.group()
def student():
    """Manage students"""
    pass

@student.command()
@click.option('--dni', required=True, help='Student DNI')
@click.option('--nombre', required=True, help='Student name')
@click.option('--email', required=True, help='Student email')
@click.option('--output', default='table', type=click.Choice(['table', 'json']))
def create(dni: str, nombre: str, email: str, output: str):
    """Create a new student"""
    
    from src.cli.commands.student import create_student
    
    result = create_student(dni, nombre, email, output=output)
    
    if result:
        click.echo("✓ Student created")

# ═══════════════════════════════════════════════════════════════════════════════
# HEALTH COMMANDS
# ═══════════════════════════════════════════════════════════════════════════════

@cli.group()
def health():
    """System health"""
    pass

@health.command()
@click.option('--output', default='table', type=click.Choice(['table', 'json']))
def status(output: str):
    """Check system health"""
    
    from src.cli.commands.health import check_health
    
    result = check_health(output=output)

if __name__ == '__main__':
    cli()
```

---

## PARTE 4: FLUJOS DE EJECUCIÓN

### Flujo 1: REST API (Django)

```
HTTP POST /api/students/
  ↓
apps/students/views.py (REST view)
  ↓
apps/tasks/sagas.py (encola tarea Celery)
  ↓
Celery worker ejecuta process_student_saga_task
  ↓
src/use_cases/process_student.py (lógica pura)
  ↓
src/services/teams.py (Teams API)
src/services/moodle.py (Moodle API)
src/services/email.py (Email API)
  ↓
Response: {'status': 'queued', 'task_id': '...'}
```

### Flujo 2: CLI (Sin Django web)

```
python src/cli/main.py student create --dni 12345678 --nombre "Juan"
  ↓
src/cli/main.py (CLI entry)
  ↓
src/cli/commands/student.py (comando)
  ↓
src/use_cases/process_student.py (lógica pura)
  ↓
src/services/teams.py
src/services/moodle.py
src/services/email.py
  ↓
print_saga_result (tabla o JSON)
```

### Flujo 3: Celery Worker (Background)

```
Celery worker lee redis/teams queue
  ↓
execute process_student_saga_task(student_id)
  ↓
src/use_cases/process_student.py (misma lógica)
  ↓
src/repositories/DjangoStudentRepository (acceso a BD)
  ↓
Guarda resultado en PostgreSQL
  ↓
Flower muestra progreso
```

---

## PARTE 5: CONFIGURACIÓN (settings.py)

```python
# config/settings.py

# Servicios
TEAMS_CONFIG = {
    'graph_api_url': os.getenv('TEAMS_GRAPH_API_URL'),
    'token': os.getenv('TEAMS_TOKEN'),
    'failure_threshold': 5,
    'reset_timeout': 60,
    'request_timeout': 5,
}

MOODLE_CONFIG = {
    'url': os.getenv('MOODLE_URL'),
    'token': os.getenv('MOODLE_TOKEN'),
    'failure_threshold': 5,
    'reset_timeout': 60,
    'request_timeout': 5,
}

EMAIL_CONFIG = {
    'smtp_host': os.getenv('SMTP_HOST'),
    'smtp_port': int(os.getenv('SMTP_PORT', 587)),
    'sender_email': os.getenv('SENDER_EMAIL'),
    'password': os.getenv('SENDER_PASSWORD'),
}

# Celery
CELERY_BROKER_URL = 'redis://localhost:6379/0'
CELERY_RESULT_BACKEND = 'redis://localhost:6379/1'

CELERY_BEAT_SCHEDULE = {
    'cleanup-stale-sagas': {
        'task': 'apps.tasks.cleanup.cleanup_stale_sagas',
        'schedule': timedelta(minutes=5),
    },
}

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'lucy',
        'ISOLATION_LEVEL': 3,  # REPEATABLE_READ
        'ATOMIC_REQUESTS': True,
    }
}
```

---

## RESUMEN: ARQUITECTURA HÍBRIDA

| Aspecto | Solución |
|---------|----------|
| **REST API** | Django Views + DRF |
| **Tareas Async** | Celery + Redis |
| **Lógica Pura** | src/use_cases (sin Django) |
| **Servicios** | src/services (clases puras + circuit breaker) |
| **Datos** | src/repositories (interface + Django ORM impl) |
| **CLI** | src/cli/main.py (click) |
| **Dominio** | src/domain (modelos puros) |
| **Tests** | src/tests (unitarios + integración) |

**Resultado:** 
- ✅ No hay código duplicado
- ✅ Testeable (inyección de dependencias)
- ✅ Escalable (capas bien separadas)
- ✅ Flexible (puedo cambiar BD sin tocar lógica)
- ✅ Sin overhead (Django solo donde lo necesito)

