---
File: docs/thinking/ENUMS_CENTRALIZADOS.md
Description: Enums centralizados de LUCY 2.0 con métodos útiles y mapeos.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
---

# LUCY 2.0 - ENUMS CENTRALIZADOS

**Objetivo:** Un único lugar para todos los enums.
Evita typos, mejora typing, mejor validación.

---

## `src/domain/enums.py` (Todos los enums)

```python
"""
Enumeraciones centralizadas de LUCY.

Single source of truth para tipos, estados, acciones, etc.
"""

from enum import Enum

# ═══════════════════════════════════════════════════════════════════════════════
# TIPOS DE PERSONAS
# ═══════════════════════════════════════════════════════════════════════════════

class PersonType(Enum):
    """Tipo de persona en el sistema"""
    STUDENT = "student"           # Alumno de grado
    POSTGRADUATE = "postgraduate" # Alumno de posgrado
    CIVILIAN = "civilian"         # Profesor, administrativo, etc
    
    def __str__(self):
        return self.value
    
    def __repr__(self):
        return f"PersonType.{self.name}"

# ═══════════════════════════════════════════════════════════════════════════════
# ESTADO DE PERSONAS
# ═══════════════════════════════════════════════════════════════════════════════

class PersonStatus(Enum):
    """Estado de una persona"""
    ACTIVE = "active"
    SUSPENDED = "suspended"
    DELETED = "deleted"  # Soft delete
    
    def __str__(self):
        return self.value

# ═══════════════════════════════════════════════════════════════════════════════
# SERVICIOS (Plataformas)
# ═══════════════════════════════════════════════════════════════════════════════

class ServiceType(Enum):
    """Servicios disponibles en el sistema"""
    TEAMS = "teams"       # Microsoft Teams
    MOODLE = "moodle"     # Moodle LMS
    EVELIA = "evelia"     # Sistema Evelia (sin API)
    
    # Futuros servicios
    # GOOGLE_WORKSPACE = "google_workspace"
    # CANVAS = "canvas"
    
    def __str__(self):
        return self.value

# ═══════════════════════════════════════════════════════════════════════════════
# TIPOS DE ACCIONES
# ═══════════════════════════════════════════════════════════════════════════════

class ActionType(Enum):
    """Tipos de acciones que se pueden ejecutar"""
    CREATE_USER_TEAMS = "create_user_teams"      # Crear usuario en Teams
    CREATE_USER_MOODLE = "create_user_moodle"    # Crear usuario en Moodle
    CREATE_USER_EVELIA = "create_user_evelia"    # Crear usuario en Evelia
    
    # Futuras acciones
    # ENROLL_COURSE = "enroll_course"
    # DEACTIVATE_ACCOUNT = "deactivate_account"
    
    def __str__(self):
        return self.value
    
    @property
    def service(self) -> 'ServiceType':
        """
        Obtener servicio asociado a esta acción.
        
        Ejemplo:
            ActionType.CREATE_USER_TEAMS.service → ServiceType.TEAMS
        """
        mapping = {
            ActionType.CREATE_USER_TEAMS: ServiceType.TEAMS,
            ActionType.CREATE_USER_MOODLE: ServiceType.MOODLE,
            ActionType.CREATE_USER_EVELIA: ServiceType.EVELIA,
        }
        return mapping[self]

# ═══════════════════════════════════════════════════════════════════════════════
# ESTADO DE ACCIONES
# ═══════════════════════════════════════════════════════════════════════════════

class ActionStatus(Enum):
    """Estado de una acción dentro de una SAGA"""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    COMPENSATING = "compensating"
    COMPENSATED = "compensated"
    
    def __str__(self):
        return self.value
    
    def is_terminal(self) -> bool:
        """¿Es estado terminal? (no cambiar más)"""
        return self in [ActionStatus.SUCCESS, ActionStatus.FAILED, ActionStatus.COMPENSATED]
    
    def is_error(self) -> bool:
        """¿Es estado de error?"""
        return self in [ActionStatus.FAILED]

# ═══════════════════════════════════════════════════════════════════════════════
# ESTADO DE SAGA
# ═══════════════════════════════════════════════════════════════════════════════

class SagaStatus(Enum):
    """Estado general de una SAGA"""
    PENDING = "pending"                        # Esperando inicio
    RUNNING = "running"                        # Ejecutando acciones
    COMPLETED = "completed"                    # Todas OK
    PARTIALLY_COMPLETED = "partially_completed"  # Algunas OK, algunas con warnings
    FAILED = "failed"                          # Falló en mitad
    COMPENSATING = "compensating"              # Haciendo rollback
    COMPENSATED = "compensated"                # Rollback completado
    
    def __str__(self):
        return self.value
    
    def is_terminal(self) -> bool:
        """¿Es estado terminal?"""
        return self in [
            SagaStatus.COMPLETED,
            SagaStatus.PARTIALLY_COMPLETED,
            SagaStatus.FAILED,
            SagaStatus.COMPENSATED,
        ]
    
    def is_success(self) -> bool:
        """¿SAGA fue exitosa (total o parcial)?"""
        return self in [SagaStatus.COMPLETED, SagaStatus.PARTIALLY_COMPLETED]
    
    def is_failure(self) -> bool:
        """¿SAGA fue fallida?"""
        return self in [SagaStatus.FAILED, SagaStatus.COMPENSATING]

# ═══════════════════════════════════════════════════════════════════════════════
# ESTADO DE CUENTA DE USUARIO
# ═══════════════════════════════════════════════════════════════════════════════

class UserAccountStatus(Enum):
    """Estado de una cuenta de usuario en un servicio"""
    ACTIVE = "active"
    SUSPENDED = "suspended"
    DELETED = "deleted"
    PENDING = "pending"  # Aún no creada
    
    def __str__(self):
        return self.value

# ═══════════════════════════════════════════════════════════════════════════════
# ESTADO DE CIRCUIT BREAKER
# ═══════════════════════════════════════════════════════════════════════════════

class CircuitState(Enum):
    """Estado de un circuit breaker"""
    CLOSED = "closed"       # Normal, enviando requests
    OPEN = "open"          # Falló mucho, NO enviar
    HALF_OPEN = "half_open"  # Probando si se recuperó
    
    def __str__(self):
        return self.value
    
    def is_healthy(self) -> bool:
        """¿El servicio está disponible?"""
        return self == CircuitState.CLOSED

# ═══════════════════════════════════════════════════════════════════════════════
# FUENTES DE DATOS
# ═══════════════════════════════════════════════════════════════════════════════

class DataSource(Enum):
    """De dónde vino la persona/datos"""
    SIAL = "sial"           # Sistema académico (fuente de verdad)
    FORM = "form"           # Formulario web
    API = "api"             # API REST
    CLI = "cli"             # Línea de comandos
    IMPORT = "import"       # Importación/sincronización
    MANUAL = "manual"       # Entrada manual (admin)
    
    def __str__(self):
        return self.value

# ═══════════════════════════════════════════════════════════════════════════════
# TIPOS DE AUDITORÍA
# ═══════════════════════════════════════════════════════════════════════════════

class AuditActionType(Enum):
    """Tipos de acciones que se auditan"""
    CREATE_PERSON = "create_person"
    UPDATE_PERSON = "update_person"
    DELETE_PERSON = "delete_person"
    
    CREATE_USER_ACCOUNT = "create_user_account"
    UPDATE_USER_ACCOUNT = "update_user_account"
    DELETE_USER_ACCOUNT = "delete_user_account"
    
    CREATE_SAGA = "create_saga"
    COMPLETE_SAGA = "complete_saga"
    FAIL_SAGA = "fail_saga"
    COMPENSATE_SAGA = "compensate_saga"
    
    SYNC_SIAL = "sync_sial"
    CLEANUP_SAGA = "cleanup_saga"
    
    def __str__(self):
        return self.value

# ═══════════════════════════════════════════════════════════════════════════════
# ESTADO DE AUDITORÍA
# ═══════════════════════════════════════════════════════════════════════════════

class AuditStatus(Enum):
    """Estado de la acción auditada"""
    SUCCESS = "success"
    FAILED = "failed"
    WARNING = "warning"
    INFO = "info"
    
    def __str__(self):
        return self.value

# ═══════════════════════════════════════════════════════════════════════════════
# VALIDACIONES
# ═══════════════════════════════════════════════════════════════════════════════

def validate_service(value: str) -> ServiceType:
    """
    Validar y convertir string a ServiceType.
    
    Uso:
        service = validate_service('teams')  # → ServiceType.TEAMS
        service = validate_service('invalid')  # → ValueError
    """
    try:
        return ServiceType(value)
    except ValueError:
        valid = ', '.join([s.value for s in ServiceType])
        raise ValueError(f"Invalid service: {value}. Must be one of: {valid}")

def validate_action(value: str) -> ActionType:
    """Validar y convertir string a ActionType"""
    try:
        return ActionType(value)
    except ValueError:
        valid = ', '.join([a.value for a in ActionType])
        raise ValueError(f"Invalid action: {value}. Must be one of: {valid}")

def validate_person_type(value: str) -> PersonType:
    """Validar y convertir string a PersonType"""
    try:
        return PersonType(value)
    except ValueError:
        valid = ', '.join([p.value for p in PersonType])
        raise ValueError(f"Invalid person_type: {value}. Must be one of: {valid}")

# ═══════════════════════════════════════════════════════════════════════════════
# MAPEOS ÚTILES
# ═══════════════════════════════════════════════════════════════════════════════

# Qué servicios soporta cada person_type
PERSON_TYPE_SERVICES = {
    PersonType.STUDENT: [ServiceType.TEAMS, ServiceType.MOODLE, ServiceType.EVELIA],
    PersonType.POSTGRADUATE: [ServiceType.TEAMS, ServiceType.MOODLE, ServiceType.EVELIA],
    PersonType.CIVILIAN: [ServiceType.TEAMS, ServiceType.EVELIA],  # No Moodle
}

# Acciones necesarias para crear usuario (en orden)
REQUIRED_ACTIONS = [
    ActionType.CREATE_USER_TEAMS,      # Primero Teams
    ActionType.CREATE_USER_MOODLE,     # Luego Moodle (depende de Teams)
    ActionType.CREATE_USER_EVELIA,     # Evelia (independiente)
]

# Mapeo: acción → servicio
ACTION_TO_SERVICE = {
    ActionType.CREATE_USER_TEAMS: ServiceType.TEAMS,
    ActionType.CREATE_USER_MOODLE: ServiceType.MOODLE,
    ActionType.CREATE_USER_EVELIA: ServiceType.EVELIA,
}

# Mapeo: servicio → acción de creación
SERVICE_CREATE_ACTION = {
    ServiceType.TEAMS: ActionType.CREATE_USER_TEAMS,
    ServiceType.MOODLE: ActionType.CREATE_USER_MOODLE,
    ServiceType.EVELIA: ActionType.CREATE_USER_EVELIA,
}
```

---

## Ahora ACTUALIZAR todos los archivos para usar estos enums:

### `src/domain/person.py` (ACTUALIZADO)

```python
"""
Modelos de dominio: Personas.
"""

from dataclasses import dataclass
from typing import Optional
from datetime import datetime

from .enums import PersonType, PersonStatus

@dataclass
class Person:
    """Persona genérica"""
    
    id: str
    dni: str
    nombre: str
    email_personal: str
    person_type: PersonType  # ← Ahora es Enum
    status: PersonStatus = PersonStatus.ACTIVE  # ← Ahora es Enum
    source: str = "manual"
    created_at: Optional[datetime] = None
    
    def validate(self):
        if not self.dni or len(self.dni) < 7:
            raise ValueError(f"Invalid DNI: {self.dni}")
        
        if not isinstance(self.person_type, PersonType):
            raise ValueError(f"Invalid person_type: {self.person_type}")
        
        if not isinstance(self.status, PersonStatus):
            raise ValueError(f"Invalid status: {self.status}")

@dataclass
class Student(Person):
    person_type: PersonType = PersonType.STUDENT

@dataclass
class Postgraduate(Person):
    person_type: PersonType = PersonType.POSTGRADUATE

@dataclass
class Civilian(Person):
    person_type: PersonType = PersonType.CIVILIAN
```

### `src/domain/user_account.py` (ACTUALIZADO)

```python
"""
Cuenta de usuario en servicio.
"""

from dataclasses import dataclass
from typing import Optional
from datetime import datetime

from .enums import ServiceType, UserAccountStatus

@dataclass
class UserAccount:
    """Cuenta de usuario (genérica para cualquier servicio)"""
    
    id: str
    person_id: str
    service: ServiceType  # ← Ahora es Enum (TEAMS, MOODLE, EVELIA)
    account_id: str
    status: UserAccountStatus = UserAccountStatus.ACTIVE  # ← Ahora es Enum
    created_at: Optional[datetime] = None
    
    def validate(self):
        if not isinstance(self.service, ServiceType):
            raise ValueError(f"Invalid service: {self.service}")
        
        if not isinstance(self.status, UserAccountStatus):
            raise ValueError(f"Invalid status: {self.status}")
        
        if not self.account_id:
            raise ValueError("account_id required")
```

### `src/domain/saga.py` (ACTUALIZADO)

```python
"""
SAGA Pattern con enums.
"""

from dataclasses import dataclass, field
from typing import Optional, Dict, Any
from datetime import datetime

from .enums import SagaStatus, ActionType, ActionStatus

@dataclass
class ActionState:
    """Estado de una acción dentro de SAGA"""
    
    action_type: ActionType  # ← Ahora es Enum
    status: ActionStatus = ActionStatus.PENDING  # ← Ahora es Enum
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

@dataclass
class SagaStateData:
    """Estado de una SAGA"""
    
    saga_id: str
    person_id: str
    saga_state: SagaStatus = SagaStatus.PENDING  # ← Ahora es Enum
    
    actions: Dict[ActionType, ActionState] = field(default_factory=dict)  # ← Key es Enum
    
    created_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    
    def add_action(self, action_type: ActionType):
        """Agregar acción"""
        self.actions[action_type] = ActionState(action_type=action_type)
    
    def mark_action_success(self, action_type: ActionType, result: Dict[str, Any]):
        """Marcar como éxito"""
        self.actions[action_type].status = ActionStatus.SUCCESS
        self.actions[action_type].result = result
        self.actions[action_type].completed_at = datetime.now()
    
    def mark_action_failed(self, action_type: ActionType, error: str):
        """Marcar como fallo"""
        self.actions[action_type].status = ActionStatus.FAILED
        self.actions[action_type].error = error
        self.actions[action_type].completed_at = datetime.now()
        self.saga_state = SagaStatus.FAILED
    
    def get_failed_actions(self) -> list[ActionType]:
        """Obtener acciones que fallaron"""
        return [
            action_type
            for action_type, state in self.actions.items()
            if state.status == ActionStatus.FAILED
        ]
    
    def should_compensate(self) -> bool:
        """¿Hay que hacer rollback?"""
        return len(self.get_failed_actions()) > 0
```

### `src/services/teams.py` (ACTUALIZADO)

```python
"""
Teams service con enums.
"""

import requests
from typing import Dict, Any
import logging

from .base import BaseService
from src.domain.enums import ServiceType

logger = logging.getLogger(__name__)

class TeamsServiceError(Exception):
    pass

class TeamsService(BaseService):
    """Servicio Teams: crear, obtener, deactivar cuentas"""
    
    SERVICE_TYPE = ServiceType.TEAMS  # ← Constante de clase
    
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
    
    def create_account(
        self,
        account_id: str,
        email: str,
        display_name: str
    ) -> Dict[str, Any]:
        """Crear cuenta en Teams"""
        
        def _request():
            response = requests.post(
                f"{self.graph_api_url}/users",
                json={
                    'userPrincipalName': email,
                    'mailNickname': account_id,
                    'displayName': display_name,
                },
                headers=self.headers,
                timeout=self.request_timeout,
            )
            
            if response.status_code != 201:
                raise TeamsServiceError(
                    f"Teams API {response.status_code}: {response.text}"
                )
            
            return response.json()
        
        result = self.call(_request)
        
        return {
            'success': True,
            'user_id': result['id'],
            'account_id': account_id,
            'email': email,
        }
```

### `src/repositories/user_account_repository.py` (ACTUALIZADO)

```python
"""
Repository para UserAccount con enums.
"""

from abc import ABC, abstractmethod
from typing import Optional

from src.domain.user_account import UserAccount
from src.domain.enums import ServiceType, UserAccountStatus

class UserAccountRepository(ABC):
    """Interface para acceso a cuentas"""
    
    @abstractmethod
    def get_by_account_id(
        self,
        account_id: str,
        service: ServiceType  # ← Ahora es Enum
    ) -> Optional[UserAccount]:
        """Obtener cuenta por account_id y servicio"""
        pass
    
    @abstractmethod
    def create(
        self,
        person_id: str,
        service: ServiceType,  # ← Ahora es Enum
        account_id: str,
        status: UserAccountStatus = UserAccountStatus.ACTIVE,  # ← Ahora es Enum
    ) -> UserAccount:
        """Crear cuenta"""
        pass
    
    @abstractmethod
    def update_status(
        self,
        account_id: str,
        service: ServiceType,  # ← Ahora es Enum
        status: UserAccountStatus,  # ← Ahora es Enum
    ):
        """Actualizar estado de cuenta"""
        pass

# ═══════════════════════════════════════════════════════════════════════════════
# IMPLEMENTACIÓN CON DJANGO ORM
# ═══════════════════════════════════════════════════════════════════════════════

class DjangoUserAccountRepository(UserAccountRepository):
    """Implementación con Django ORM"""
    
    def get_by_account_id(
        self,
        account_id: str,
        service: ServiceType
    ) -> Optional[UserAccount]:
        from apps.user_accounts.models import UserAccount as DjangoUserAccount
        
        try:
            django_account = DjangoUserAccount.objects.get(
                account_id=account_id,
                service=service.value  # ← Convertir Enum a string para BD
            )
            return self._to_domain(django_account)
        except DjangoUserAccount.DoesNotExist:
            return None
    
    def create(
        self,
        person_id: str,
        service: ServiceType,
        account_id: str,
        status: UserAccountStatus = UserAccountStatus.ACTIVE,
    ) -> UserAccount:
        from apps.user_accounts.models import UserAccount as DjangoUserAccount
        
        django_account = DjangoUserAccount.objects.create(
            person_id=person_id,
            service=service.value,  # ← Enum → string
            account_id=account_id,
            status=status.value,    # ← Enum → string
        )
        
        return self._to_domain(django_account)
    
    def _to_domain(self, django_obj) -> UserAccount:
        """Convertir Django model a domain model"""
        return UserAccount(
            id=str(django_obj.id),
            person_id=str(django_obj.person_id),
            service=ServiceType(django_obj.service),  # ← string → Enum
            account_id=django_obj.account_id,
            status=UserAccountStatus(django_obj.status),  # ← string → Enum
            created_at=django_obj.created_at,
        )
```

### `apps/user_accounts/models.py` (Django ORM - ACTUALIZADO)

```python
"""
Modelo Django para UserAccount.
"""

from django.db import models
from django.core.validators import RegexValidator

from src.domain.enums import ServiceType, UserAccountStatus

class UserAccount(models.Model):
    """
    Cuenta de usuario en un servicio externo.
    
    Campos de enum usan choices de Django.
    """
    
    SERVICE_CHOICES = [(s.value, s.name) for s in ServiceType]
    STATUS_CHOICES = [(s.value, s.name) for s in UserAccountStatus]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    
    person = models.ForeignKey('persons.Person', on_delete=models.CASCADE)
    
    service = models.CharField(
        max_length=50,
        choices=SERVICE_CHOICES,  # ← De los valores de ServiceType enum
    )
    
    account_id = models.CharField(
        max_length=255,
        validators=[RegexValidator(r'^[a-zA-Z0-9_\-\.]+$')],
    )
    
    status = models.CharField(
        max_length=50,
        choices=STATUS_CHOICES,  # ← De los valores de UserAccountStatus enum
        default=UserAccountStatus.ACTIVE.value,
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = [('person', 'service')]
        indexes = [
            models.Index(fields=['service', 'account_id']),
        ]
    
    def __str__(self):
        return f"{self.get_service_display()} account for {self.person.dni}"
```

---

## BENEFICIOS DE USAR ENUMS

```python
# ❌ ANTES (strings, propenso a typos)
service = "teeams"  # TYPO: no se detecta hasta runtime
result = service.lower()  # Podrías hacer .lower()

# ✓ AHORA (enums, validación en tiempo de compilación)
service = ServiceType.TEAMS  # IDE te autocompleta
# service = ServiceType.TEEAMS  # ❌ Error: no existe

# Comparaciones seguras
if service == ServiceType.TEAMS:  # Seguro
    pass

if service.value == "teams":  # Comparar con string si lo necesitas
    pass

# Iteración
for service in ServiceType:
    print(service)  # ServiceType.TEAMS, ServiceType.MOODLE, etc

# Métodos útiles
if service.is_healthy():  # Métodos custom en los enums
    pass
```

---

## CAMBIOS EN TODO EL CÓDIGO

Ahora actualizar:

```
✓ src/domain/enums.py (NUEVO)
✓ src/domain/person.py (actualizar imports)
✓ src/domain/user_account.py (actualizar imports)
✓ src/domain/saga.py (actualizar imports)
✓ src/services/teams.py
✓ src/services/moodle.py
✓ src/services/evelia.py
✓ src/use_cases/create_user_teams.py
✓ src/use_cases/create_user_moodle.py
✓ src/use_cases/create_user.py
✓ src/repositories/user_account_repository.py
✓ apps/persons/models.py
✓ apps/user_accounts/models.py
✓ apps/audit/models.py
✓ apps/monitoring/models.py
✓ apps/tasks/actions.py
✓ src/cli/commands/person.py
```

---

