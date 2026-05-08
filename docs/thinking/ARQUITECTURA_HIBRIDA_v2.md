---
File: docs/thinking/ARQUITECTURA_HIBRIDA_v2.md
Description: Arquitectura híbrida de LUCY 2.0 con niveles, principios, flujos y decisiones de diseño.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
---

# LUCY 2.0 - ARQUITECTURA HÍBRIDA v2 (Genérica: Person-centric)

**Objetivo:** Sistema genérico que funciona con cualquier tipo de persona (Student, Postgraduate, Civilian).
Acciones separadas para cada servicio (Teams, Moodle, Evelia, etc).

---

## PARTE 1: ESTRUCTURA DE CARPETAS (ACTUALIZADA)

```
lucy/
├── manage.py
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── celery.py
│
├── apps/                              # Django apps (ORM + REST)
│   ├── __init__.py
│   ├── persons/                       # ← Nueva app genérica
│   │   ├── models.py                  # Person, Student, Postgraduate, Civilian
│   │   ├── serializers.py
│   │   ├── views.py                   # REST: crear person, listar, etc
│   │   ├── urls.py
│   │   ├── admin.py
│   │   └── migrations/
│   │
│   ├── user_accounts/                 # ← Cuentas en servicios
│   │   ├── models.py                  # UserAccount (genérico para Teams, Moodle, etc)
│   │   ├── admin.py
│   │   └── migrations/
│   │
│   ├── audit/
│   │   ├── models.py
│   │   ├── admin.py
│   │   └── migrations/
│   │
│   ├── monitoring/
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   └── migrations/
│   │
│   └── tasks/                         # Celery tasks
│       ├── __init__.py
│       ├── celery_app.py
│       ├── actions.py                 # ← Acciones genéricas (crear_usuario_teams, etc)
│       └── cleanup.py
│
├── src/                               # Clases puras (sin Django)
│   ├── __init__.py
│   │
│   ├── domain/                        # Modelos de dominio (lógica pura)
│   │   ├── __init__.py
│   │   ├── person.py                  # Person (base), Student, Postgraduate, Civilian
│   │   ├── user_account.py            # UserAccount (genérico)
│   │   ├── action.py                  # Action enum (crear_teams, crear_moodle, etc)
│   │   ├── saga.py                    # SagaState (igual, pero genérico)
│   │   └── exceptions.py
│   │
│   ├── services/                      # Servicios por plataforma
│   │   ├── __init__.py
│   │   ├── base.py                    # BaseService (circuit breaker, retry)
│   │   ├── teams.py                   # TeamsService (crear_usuario_teams)
│   │   ├── moodle.py                  # MoodleService (crear_usuario_moodle)
│   │   └── evelia.py                  # EveliaService (crear_usuario_evelia, sin API)
│   │
│   ├── repositories/                  # Acceso a datos (abstracción)
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── person_repository.py       # Interface + Django impl
│   │   ├── user_account_repository.py
│   │   └── audit_repository.py
│   │
│   ├── use_cases/                     # Orquestación (sin Django)
│   │   ├── __init__.py
│   │   ├── create_user.py             # crear_usuario (genérico, SAGA padre)
│   │   ├── create_user_teams.py       # crear_usuario_teams (acción)
│   │   ├── create_user_moodle.py      # crear_usuario_moodle (acción)
│   │   ├── create_user_evelia.py      # crear_usuario_evelia (acción)
│   │   ├── sync_sial.py               # Sincronizar desde SIAL
│   │   └── cleanup_sagas.py
│   │
│   ├── adapters/
│   │   ├── __init__.py
│   │   ├── db.py
│   │   ├── redis.py
│   │   ├── config.py
│   │   └── logger.py
│   │
│   ├── cli/                           # CLI
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── commands/
│   │   │   ├── __init__.py
│   │   │   ├── person.py              # CLI: crear persona
│   │   │   ├── actions.py             # CLI: crear_usuario_teams, etc
│   │   │   ├── health.py
│   │   │   └── cleanup.py
│   │   └── outputs.py
│   │
│   └── tests/
│       ├── __init__.py
│       ├── unit/
│       │   ├── test_person.py
│       │   ├── test_teams_service.py
│       │   ├── test_moodle_service.py
│       │   └── test_saga_logic.py
│       ├── integration/
│       │   ├── test_full_saga.py
│       │   └── test_concurrency.py
│       └── fixtures/
│           └── sample_data.py
│
├── docker/
│   ├── Dockerfile
│   ├── docker-compose.yml
│   └── .env.example
│
├── scripts/
│   ├── setup.sh
│   ├── migrate.sh
│   ├── run_celery.sh
│   └── run_flower.sh
│
├── requirements.txt
├── .env.example
├── README.md
└── pytest.ini
```

---

## PARTE 2: MODELOS DE DOMINIO (GENÉRICOS)

### `src/domain/person.py` (Base + tipos)

```python
"""
Modelos de dominio: Personas (genérico).

Person (base)
├─ Student (alumno)
├─ Postgraduate (posgrado)
└─ Civilian (no alumno)
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional
from datetime import datetime

class PersonType(Enum):
    """Tipo de persona en el sistema"""
    STUDENT = "student"           # Alumno de grado
    POSTGRADUATE = "postgraduate" # Alumno de posgrado
    CIVILIAN = "civilian"         # Profesor, administrativo, etc

class PersonStatus(Enum):
    """Estado de la persona"""
    ACTIVE = "active"
    SUSPENDED = "suspended"
    DELETED = "deleted"

@dataclass
class Person:
    """
    Entidad de dominio: Persona (genérica).
    
    Todas las personas comparten:
    - DNI (identificador único)
    - Nombre
    - Email personal
    - Tipo (student, postgraduate, civilian)
    - Estado (active, suspended, deleted)
    
    Sin referencias a Django, BD o servicios.
    """
    
    id: str
    dni: str
    nombre: str
    email_personal: str
    person_type: PersonType
    status: PersonStatus = PersonStatus.ACTIVE
    source: str = "manual"  # 'sial', 'manual', 'form'
    created_at: Optional[datetime] = None
    
    def validate(self):
        """Validaciones de dominio"""
        if not self.dni or len(self.dni) < 7:
            raise ValueError(f"Invalid DNI: {self.dni}")
        
        if not self.nombre or len(self.nombre) < 2:
            raise ValueError(f"Invalid nombre: {self.nombre}")
        
        if '@' not in self.email_personal:
            raise ValueError(f"Invalid email: {self.email_personal}")
        
        if not isinstance(self.person_type, PersonType):
            raise ValueError(f"Invalid person_type: {self.person_type}")
    
    def is_active(self) -> bool:
        return self.status == PersonStatus.ACTIVE
    
    def can_be_reactivated(self) -> bool:
        return self.status == PersonStatus.SUSPENDED

# Tipos específicos (heredan de Person)

@dataclass
class Student(Person):
    """Alumno de grado"""
    person_type: PersonType = PersonType.STUDENT
    carreras: Optional[list] = None  # Lista de carreras
    
    def __post_init__(self):
        self.person_type = PersonType.STUDENT

@dataclass
class Postgraduate(Person):
    """Alumno de posgrado"""
    person_type: PersonType = PersonType.POSTGRADUATE
    programa: Optional[str] = None  # Programa de posgrado
    
    def __post_init__(self):
        self.person_type = PersonType.POSTGRADUATE

@dataclass
class Civilian(Person):
    """No alumno (profesor, administrativo, etc)"""
    person_type: PersonType = PersonType.CIVILIAN
    rol: Optional[str] = None  # 'profesor', 'administrativo'
    
    def __post_init__(self):
        self.person_type = PersonType.CIVILIAN
```

### `src/domain/action.py` (Acciones genéricas)

```python
"""
Acciones: Crear usuario en cada servicio.

Cada acción es independiente, puede fallar sin afectar otras.
"""

from enum import Enum

class ActionType(Enum):
    """Tipos de acciones disponibles"""
    CREATE_USER_TEAMS = "create_user_teams"      # Crear en Teams
    CREATE_USER_MOODLE = "create_user_moodle"    # Crear en Moodle
    CREATE_USER_EVELIA = "create_user_evelia"    # Crear en Evelia
    # ... otros servicios futuros

class ActionStatus(Enum):
    """Estado de una acción"""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    COMPENSATING = "compensating"
    COMPENSATED = "compensated"
```

### `src/domain/user_account.py` (Cuenta genérica)

```python
"""
Cuenta de usuario en un servicio (genérica).

Puede ser Teams, Moodle, Evelia, etc.
"""

from dataclasses import dataclass
from typing import Optional
from datetime import datetime

@dataclass
class UserAccount:
    """
    Cuenta de usuario en un servicio externo.
    
    Genérica: funciona para Teams, Moodle, Evelia, etc.
    """
    
    id: str
    person_id: str
    service: str  # 'teams', 'moodle', 'evelia'
    account_id: str  # ID en el servicio (ej: 'a12345678' en Teams)
    status: str  # 'active', 'suspended'
    created_at: Optional[datetime] = None
    
    def validate(self):
        if not self.service or self.service not in ['teams', 'moodle', 'evelia']:
            raise ValueError(f"Invalid service: {self.service}")
        
        if not self.account_id:
            raise ValueError("account_id required")
```

### `src/domain/saga.py` (SAGA genérica)

```python
"""
SAGA Pattern: Orquestación de acciones.

Una SAGA ejecuta múltiples acciones (crear_usuario_teams, crear_usuario_moodle, etc).
Si una falla, compensa las anteriores.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, Dict, Any, List
from datetime import datetime

class SagaState(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    PARTIALLY_COMPLETED = "partially_completed"
    FAILED = "failed"
    COMPENSATING = "compensating"

@dataclass
class ActionState:
    """Estado de una acción dentro de la SAGA"""
    action_type: str  # 'create_user_teams', 'create_user_moodle'
    status: str = "pending"  # pending, running, success, failed
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

@dataclass
class SagaStateData:
    """
    Estado de una SAGA: ejecuta múltiples acciones.
    
    Flujo:
    1. create_user_teams (acción 1)
    2. create_user_moodle (acción 2)
    3. Si alguna falla → compensar anteriores
    """
    
    saga_id: str
    person_id: str
    saga_state: SagaState = SagaState.PENDING
    
    # Lista de acciones
    actions: Dict[str, ActionState] = field(default_factory=dict)
    
    created_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    
    def add_action(self, action_type: str):
        """Agregar acción a la SAGA"""
        self.actions[action_type] = ActionState(action_type=action_type)
    
    def mark_action_success(self, action_type: str, result: Dict[str, Any]):
        """Marcar acción como éxito"""
        self.actions[action_type].status = "success"
        self.actions[action_type].result = result
        self.actions[action_type].completed_at = datetime.now()
    
    def mark_action_failed(self, action_type: str, error: str):
        """Marcar acción como falló"""
        self.actions[action_type].status = "failed"
        self.actions[action_type].error = error
        self.actions[action_type].completed_at = datetime.now()
        self.saga_state = SagaState.FAILED
    
    def get_failed_actions(self) -> List[str]:
        """Obtener acciones que fallaron"""
        return [
            action_type
            for action_type, state in self.actions.items()
            if state.status == "failed"
        ]
    
    def should_compensate(self) -> bool:
        """¿Hay que hacer rollback?"""
        # Si alguna acción falló, compensar
        return len(self.get_failed_actions()) > 0
```

---

## PARTE 3: SERVICIOS (Genéricos)

### `src/services/teams.py` (Crear usuario Teams)

```python
"""
Servicio Teams: crear_usuario_teams.

Este es el servicio que implementa la acción "crear en Teams".
"""

import requests
from typing import Dict, Any
import logging

from .base import BaseService

logger = logging.getLogger(__name__)

class TeamsServiceError(Exception):
    pass

class TeamsService(BaseService):
    """
    Servicio Teams: crear cuentas, obtener, desactivar.
    
    Independiente de person_type: funciona igual para Student, Postgraduate, Civilian.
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
    
    def create_account(
        self,
        account_id: str,  # 'a12345678'
        email: str,       # email personal
        display_name: str  # nombre para mostrar
    ) -> Dict[str, Any]:
        """
        Crear cuenta en Teams.
        
        Acciones genéricas: NO sabe si es Student, Postgraduate o Civilian.
        Solo sabe: crear este account_id con este email.
        """
        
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
        """Desactivar cuenta (compensación/rollback)"""
        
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
        
        self.call(_request)
        
        return {'success': True, 'account_id': account_id}
```

### `src/services/moodle.py` (Crear usuario Moodle)

```python
"""
Servicio Moodle: crear_usuario_moodle.

Genérico: funciona para Student, Postgraduate, Civilian.
"""

import requests
from typing import Dict, Any
import logging

from .base import BaseService

logger = logging.getLogger(__name__)

class MoodleService(BaseService):
    """
    Servicio Moodle: crear usuarios, enrolar en cursos.
    """
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(
            name='Moodle API',
            failure_threshold=config.get('failure_threshold', 5),
            reset_timeout=config.get('reset_timeout', 60),
            request_timeout=config.get('request_timeout', 5),
        )
        
        self.url = config['url']
        self.token = config['token']
    
    def create_account(
        self,
        username: str,     # 'a12345678'
        email: str,
        first_name: str,
        last_name: str,
    ) -> Dict[str, Any]:
        """
        Crear usuario en Moodle.
        
        Genérico: NO sabe person_type.
        """
        
        def _request():
            response = requests.post(
                f"{self.url}/webservice/rest/server.php",
                params={
                    'wstoken': self.token,
                    'wsfunction': 'core_user_create_users',
                    'moodlewsrestformat': 'json',
                },
                json={
                    'users': [
                        {
                            'username': username,
                            'email': email,
                            'firstname': first_name,
                            'lastname': last_name,
                            'password': self._generate_password(),
                        }
                    ]
                },
                timeout=self.request_timeout,
            )
            
            if response.status_code != 200:
                raise Exception(f"Moodle API error: {response.text}")
            
            return response.json()
        
        result = self.call(_request)
        
        return {
            'success': True,
            'user_id': result[0]['id'],
            'username': username,
        }
    
    def _generate_password(self) -> str:
        """Generar contraseña temporal"""
        import secrets
        return secrets.token_urlsafe(12)
```

### `src/services/evelia.py` (Crear usuario Evelia - sin API)

```python
"""
Servicio Evelia: crear_usuario_evelia.

Sin API disponible: solo registrar que hay que hacerlo manualmente.
"""

import logging
from typing import Dict, Any

from .base import BaseService

logger = logging.getLogger(__name__)

class EveliaService(BaseService):
    """
    Servicio Evelia: sin API.
    
    Por ahora: solo registra que hay que crear manualmente.
    Cuando tengan API: implementar igual que Teams/Moodle.
    """
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(
            name='Evelia (Manual)',
            failure_threshold=1,  # No reintentar (sin API)
            reset_timeout=60,
        )
        
        self.admin_email = config.get('admin_email')
    
    def create_account(
        self,
        account_id: str,
        email: str,
        first_name: str,
    ) -> Dict[str, Any]:
        """
        'Crear' cuenta en Evelia (registrar para hacer manualmente).
        
        Workflow:
        1. Registra en BD que hay que crear
        2. Envía email a admin
        3. Admin lo crea manualmente
        4. Admin marca como done en dashboard
        """
        
        logger.info(
            f"Evelia account needed (manual): {account_id} ({email})"
        )
        
        # Registrar que hay que hacerlo manualmente
        from apps.audit.models import ManualTask
        
        ManualTask.objects.create(
            person_id=account_id,
            service='evelia',
            action='create_account',
            status='pending',
            description=f"Create Evelia account for {first_name} ({email})",
        )
        
        # Enviar email a admin
        # self._send_admin_email(account_id, email, first_name)
        
        return {
            'success': True,
            'account_id': account_id,
            'status': 'manual_pending',
            'message': 'Admin will create manually',
        }
```

---

## PARTE 4: USE CASES (Acciones genéricas)

### `src/use_cases/create_user_teams.py` (Acción: crear en Teams)

```python
"""
Use case: crear_usuario_teams (acción específica).

Ejecuta SOLO la creación en Teams.
Independiente de person_type.
"""

from typing import Dict, Any
import logging

from src.domain.person import Person
from src.services.teams import TeamsService
from src.repositories.user_account_repository import UserAccountRepository
from src.repositories.audit_repository import AuditRepository

logger = logging.getLogger(__name__)

class CreateUserTeamsUseCase:
    """
    Crear usuario en Teams.
    
    Inyección de dependencias:
        teams_service: TeamsService
        account_repo: UserAccountRepository
        audit_repo: AuditRepository
    """
    
    def __init__(
        self,
        teams_service: TeamsService,
        account_repo: UserAccountRepository,
        audit_repo: AuditRepository,
    ):
        self.teams = teams_service
        self.account_repo = account_repo
        self.audit_repo = audit_repo
    
    def execute(self, person: Person) -> Dict[str, Any]:
        """
        Crear cuenta en Teams.
        
        Flujo:
        1. Chequear que no existe (idempotencia)
        2. Crear en Teams
        3. Guardar en BD
        4. Auditar
        """
        
        account_id = f"a{person.dni}"
        
        logger.info(f"Creating Teams account: {account_id}")
        
        try:
            # 1. Chequear que no existe
            existing = self.account_repo.get_by_account_id(account_id, 'teams')
            
            if existing and existing.status == 'active':
                logger.warning(f"Account already exists: {account_id}")
                return {
                    'status': 'skipped',
                    'reason': 'already_exists',
                    'account_id': account_id,
                }
            
            # 2. Crear en Teams
            teams_result = self.teams.create_account(
                account_id=account_id,
                email=person.email_personal,
                display_name=person.nombre,
            )
            
            if not teams_result['success']:
                raise Exception(f"Teams failed: {teams_result}")
            
            # 3. Guardar en BD
            self.account_repo.create(
                person_id=str(person.id),
                service='teams',
                account_id=account_id,
                status='active',
            )
            
            # 4. Auditar
            self.audit_repo.log_action(
                person=person,
                action='create_user_teams',
                status='success',
                extra={'account_id': account_id},
            )
            
            logger.info(f"✓ Teams account created: {account_id}")
            
            return {
                'status': 'success',
                'account_id': account_id,
                'service': 'teams',
            }
        
        except Exception as exc:
            logger.error(f"Teams creation failed: {exc}")
            
            self.audit_repo.log_action(
                person=person,
                action='create_user_teams',
                status='failed',
                extra={'error': str(exc)},
            )
            
            raise
```

### `src/use_cases/create_user_moodle.py` (Acción: crear en Moodle)

```python
"""
Use case: crear_usuario_moodle (acción específica).

Ejecuta SOLO la creación en Moodle.
Independiente de person_type.
"""

from typing import Dict, Any
import logging

from src.domain.person import Person
from src.services.moodle import MoodleService
from src.repositories.user_account_repository import UserAccountRepository
from src.repositories.audit_repository import AuditRepository

logger = logging.getLogger(__name__)

class CreateUserMoodleUseCase:
    """
    Crear usuario en Moodle.
    
    Similar a CreateUserTeamsUseCase pero para Moodle.
    """
    
    def __init__(
        self,
        moodle_service: MoodleService,
        account_repo: UserAccountRepository,
        audit_repo: AuditRepository,
    ):
        self.moodle = moodle_service
        self.account_repo = account_repo
        self.audit_repo = audit_repo
    
    def execute(self, person: Person) -> Dict[str, Any]:
        """Crear usuario en Moodle"""
        
        username = f"a{person.dni}"
        
        logger.info(f"Creating Moodle account: {username}")
        
        try:
            # Chequear que no existe
            existing = self.account_repo.get_by_account_id(username, 'moodle')
            
            if existing and existing.status == 'active':
                logger.warning(f"Account already exists: {username}")
                return {
                    'status': 'skipped',
                    'reason': 'already_exists',
                    'username': username,
                }
            
            # Crear en Moodle
            moodle_result = self.moodle.create_account(
                username=username,
                email=person.email_personal,
                first_name=person.nombre.split()[0],
                last_name=person.nombre.split()[-1] if len(person.nombre.split()) > 1 else '',
            )
            
            if not moodle_result['success']:
                raise Exception(f"Moodle failed: {moodle_result}")
            
            # Guardar en BD
            self.account_repo.create(
                person_id=str(person.id),
                service='moodle',
                account_id=username,
                status='active',
            )
            
            # Auditar
            self.audit_repo.log_action(
                person=person,
                action='create_user_moodle',
                status='success',
                extra={'username': username},
            )
            
            logger.info(f"✓ Moodle account created: {username}")
            
            return {
                'status': 'success',
                'username': username,
                'service': 'moodle',
            }
        
        except Exception as exc:
            logger.error(f"Moodle creation failed: {exc}")
            
            self.audit_repo.log_action(
                person=person,
                action='create_user_moodle',
                status='failed',
                extra={'error': str(exc)},
            )
            
            raise
```

### `src/use_cases/create_user.py` (SAGA Padre: orquesta acciones)

```python
"""
Use case: crear_usuario (SAGA padre).

Orquesta múltiples acciones (create_user_teams, create_user_moodle, etc).
Si una acción falla, compensa las anteriores.
"""

from typing import Dict, Any, List
import logging

from src.domain.person import Person
from src.domain.saga import SagaStateData, SagaState
from src.repositories.person_repository import PersonRepository
from src.repositories.audit_repository import AuditRepository
from src.use_cases.create_user_teams import CreateUserTeamsUseCase
from src.use_cases.create_user_moodle import CreateUserMoodleUseCase
from src.use_cases.create_user_evelia import CreateUserEveliaUseCase

logger = logging.getLogger(__name__)

class CreateUserUseCase:
    """
    Crear usuario: SAGA que orquesta múltiples acciones.
    
    Inyección de dependencias:
        create_teams_use_case: CreateUserTeamsUseCase
        create_moodle_use_case: CreateUserMoodleUseCase
        create_evelia_use_case: CreateUserEveliaUseCase
        person_repo: PersonRepository
        audit_repo: AuditRepository
    """
    
    def __init__(
        self,
        create_teams_use_case: CreateUserTeamsUseCase,
        create_moodle_use_case: CreateUserMoodleUseCase,
        create_evelia_use_case: CreateUserEveliaUseCase,
        person_repo: PersonRepository,
        audit_repo: AuditRepository,
        actions: List[str] = None,  # Qué acciones ejecutar
    ):
        self.create_teams = create_teams_use_case
        self.create_moodle = create_moodle_use_case
        self.create_evelia = create_evelia_use_case
        self.person_repo = person_repo
        self.audit_repo = audit_repo
        
        # Acciones a ejecutar (por defecto: todas)
        self.actions = actions or ['create_user_teams', 'create_user_moodle', 'create_user_evelia']
    
    def execute(self, person_id: str) -> Dict[str, Any]:
        """
        Ejecutar SAGA: crear usuario.
        
        Flujo:
        1. Obtener persona
        2. Crear SAGA state
        3. Ejecutar cada acción (en orden)
        4. Si falla una → compensar anteriores
        5. Devolver resultado
        """
        
        # Obtener persona
        person = self.person_repo.get_by_id(person_id)
        if not person:
            raise ValueError(f"Person {person_id} not found")
        
        # Crear SAGA state
        saga = SagaStateData(
            saga_id=self._generate_saga_id(),
            person_id=str(person.id),
        )
        
        logger.info(f"[SAGA {saga.saga_id}] Starting create_usuario for {person.dni}")
        
        saga.saga_state = SagaState.RUNNING
        
        # ═══════════════════════════════════════════════════════
        # EJECUTAR ACCIONES
        # ═══════════════════════════════════════════════════════
        
        for action_type in self.actions:
            try:
                logger.info(f"[SAGA] Executing {action_type}...")
                saga.add_action(action_type)
                
                if action_type == 'create_user_teams':
                    result = self.create_teams.execute(person)
                
                elif action_type == 'create_user_moodle':
                    result = self.create_moodle.execute(person)
                
                elif action_type == 'create_user_evelia':
                    result = self.create_evelia.execute(person)
                
                else:
                    raise ValueError(f"Unknown action: {action_type}")
                
                saga.mark_action_success(action_type, result)
                logger.info(f"[SAGA] ✓ {action_type} OK")
            
            except Exception as exc:
                logger.error(f"[SAGA] ✗ {action_type} FAILED: {exc}")
                saga.mark_action_failed(action_type, str(exc))
                
                # ═══════════════════════════════════════════════════════
                # COMPENSACIÓN: Rollback de acciones anteriores
                # ═══════════════════════════════════════════════════════
                
                if saga.should_compensate():
                    logger.warning(f"[SAGA] Starting COMPENSATION")
                    
                    try:
                        self._compensate(person, saga)
                        logger.info(f"[SAGA] ✓ Compensation OK")
                    except Exception as comp_exc:
                        logger.critical(f"[SAGA] ✗ Compensation FAILED: {comp_exc}")
                        saga.saga_state = SagaState.FAILED
                
                # Terminar SAGA
                break
        
        # ═══════════════════════════════════════════════════════
        # RESULTADO FINAL
        # ═══════════════════════════════════════════════════════
        
        if saga.saga_state == SagaState.RUNNING:
            # Todas las acciones OK
            saga.saga_state = SagaState.COMPLETED
        
        saga.completed_at = datetime.now()
        
        logger.info(f"[SAGA {saga.saga_id}] COMPLETED (state={saga.saga_state.value})")
        
        self.audit_repo.log_saga(saga, person)
        
        return {
            'saga_id': saga.saga_id,
            'person_id': str(person.id),
            'person_dni': person.dni,
            'saga_state': saga.saga_state.value,
            'actions': {
                action_type: {
                    'status': state.status,
                    'result': state.result,
                    'error': state.error,
                }
                for action_type, state in saga.actions.items()
            },
        }
    
    def _compensate(self, person: Person, saga: SagaStateData):
        """
        Compensación (rollback) de acciones.
        
        Ejemplo:
        - Si create_user_moodle falló después de create_user_teams
        - Compensar: deactivate_user_teams
        """
        
        # Obtener acciones que se completaron
        completed_actions = [
            action_type
            for action_type, state in saga.actions.items()
            if state.status == 'success'
        ]
        
        # Compensar en orden inverso (LIFO)
        for action_type in reversed(completed_actions):
            logger.warning(f"[COMPENSATION] Rolling back {action_type}")
            
            if action_type == 'create_user_teams':
                # Desactivar cuenta Teams
                self.create_teams.compensate(person)
            
            elif action_type == 'create_user_moodle':
                # Desenrolar de Moodle
                self.create_moodle.compensate(person)
    
    def _generate_saga_id(self) -> str:
        import uuid
        return str(uuid.uuid4())
```

---

## PARTE 5: TAREAS CELERY (Orquestación Django)

### `apps/tasks/actions.py` (Tareas Celery para cada acción)

```python
"""
Tareas Celery: ejecutar acciones.

Por cada acción (create_user_teams, etc), hay una tarea Celery.
"""

from celery import shared_task
from django.conf import settings

from src.use_cases.create_user_teams import CreateUserTeamsUseCase
from src.use_cases.create_user_moodle import CreateUserMoodleUseCase
from src.repositories.person_repository import DjangoPersonRepository
from src.repositories.user_account_repository import DjangoUserAccountRepository
from src.repositories.audit_repository import DjangoAuditRepository
from src.services.teams import TeamsService
from src.services.moodle import MoodleService
import logging

logger = logging.getLogger(__name__)

# ═══════════════════════════════════════════════════════════════════════════════
# TAREA 1: Crear en Teams
# ═══════════════════════════════════════════════════════════════════════════════

@shared_task(bind=True, max_retries=3, queue='teams')
def create_user_teams_task(self, person_id: str):
    """
    Tarea Celery: crear usuario en Teams.
    
    Inyecta dependencias y ejecuta use case.
    """
    
    try:
        # Inyectar dependencias
        teams_service = TeamsService(settings.TEAMS_CONFIG)
        account_repo = DjangoUserAccountRepository()
        audit_repo = DjangoAuditRepository()
        person_repo = DjangoPersonRepository()
        
        # Crear use case
        use_case = CreateUserTeamsUseCase(
            teams_service=teams_service,
            account_repo=account_repo,
            audit_repo=audit_repo,
        )
        
        # Obtener persona
        person = person_repo.get_by_id(person_id)
        
        # Ejecutar
        result = use_case.execute(person)
        
        logger.info(f"✓ Teams task completed: {result}")
        
        return result
    
    except Exception as exc:
        logger.error(f"✗ Teams task failed: {exc}")
        raise self.retry(exc=exc, countdown=60)

# ═══════════════════════════════════════════════════════════════════════════════
# TAREA 2: Crear en Moodle
# ═══════════════════════════════════════════════════════════════════════════════

@shared_task(bind=True, max_retries=3, queue='moodle')
def create_user_moodle_task(self, person_id: str):
    """Tarea Celery: crear usuario en Moodle"""
    
    try:
        moodle_service = MoodleService(settings.MOODLE_CONFIG)
        account_repo = DjangoUserAccountRepository()
        audit_repo = DjangoAuditRepository()
        person_repo = DjangoPersonRepository()
        
        use_case = CreateUserMoodleUseCase(
            moodle_service=moodle_service,
            account_repo=account_repo,
            audit_repo=audit_repo,
        )
        
        person = person_repo.get_by_id(person_id)
        result = use_case.execute(person)
        
        logger.info(f"✓ Moodle task completed: {result}")
        
        return result
    
    except Exception as exc:
        logger.error(f"✗ Moodle task failed: {exc}")
        raise self.retry(exc=exc, countdown=60)
```

---

## PARTE 6: CLI (Genérico)

### `src/cli/commands/person.py` (CLI: crear persona)

```python
"""
CLI: Crear persona.

python src/cli/main.py person create --dni 12345678 --nombre "Juan" --type student
"""

import click
from src.domain.person import Student, Postgraduate, Civilian, PersonType

def create_person(
    dni: str,
    nombre: str,
    email: str,
    person_type: str = 'student',
    output: str = 'table',
):
    """
    Crear persona desde CLI.
    
    person_type: 'student', 'postgraduate', 'civilian'
    """
    
    from src.adapters.config import ConfigLoader
    from src.repositories.person_repository import DjangoPersonRepository
    
    config = ConfigLoader.load()
    repo = DjangoPersonRepository()
    
    try:
        # Crear entidad de dominio
        if person_type == 'student':
            person = Student(
                id=generate_uuid(),
                dni=dni,
                nombre=nombre,
                email_personal=email,
            )
        elif person_type == 'postgraduate':
            person = Postgraduate(
                id=generate_uuid(),
                dni=dni,
                nombre=nombre,
                email_personal=email,
            )
        else:
            person = Civilian(
                id=generate_uuid(),
                dni=dni,
                nombre=nombre,
                email_personal=email,
            )
        
        # Validar
        person.validate()
        
        # Crear en BD
        repo.create(person)
        
        print(f"✓ Person created: {person.id}")
        
        return person
    
    except Exception as exc:
        print(f"✗ Error: {exc}")
        return None
```

### `src/cli/commands/actions.py` (CLI: ejecutar acciones)

```python
"""
CLI: Ejecutar acciones.

python src/cli/main.py actions create_user_teams --person-id abc-123
python src/cli/main.py actions create_user_moodle --person-id abc-123
"""

import click

def create_user_teams(person_id: str):
    """CLI: crear usuario en Teams"""
    
    from src.use_cases.create_user_teams import CreateUserTeamsUseCase
    from src.services.teams import TeamsService
    from src.repositories.person_repository import DjangoPersonRepository
    from src.repositories.user_account_repository import DjangoUserAccountRepository
    from src.repositories.audit_repository import DjangoAuditRepository
    from src.adapters.config import ConfigLoader
    
    config = ConfigLoader.load()
    
    teams_service = TeamsService(config['teams'])
    account_repo = DjangoUserAccountRepository()
    audit_repo = DjangoAuditRepository()
    person_repo = DjangoPersonRepository()
    
    use_case = CreateUserTeamsUseCase(
        teams_service=teams_service,
        account_repo=account_repo,
        audit_repo=audit_repo,
    )
    
    try:
        person = person_repo.get_by_id(person_id)
        result = use_case.execute(person)
        
        print(f"✓ Teams account created: {result['account_id']}")
        
        return result
    
    except Exception as exc:
        print(f"✗ Error: {exc}")
        return None
```

---

## RESUMEN: ARQUITECTURA GENÉRICA

```
Person (base)
├─ Student
├─ Postgraduate
└─ Civilian

↓

crear_usuario (SAGA padre)
├─ crear_usuario_teams (acción)
├─ crear_usuario_moodle (acción)
└─ crear_usuario_evelia (acción, sin API)

Cada acción es independiente, puede ejecutarse por:
- REST API
- CLI
- Celery worker
```

### Flujos de Ejecución

**REST API:**
```
POST /api/persons/
  ↓
apps/persons/views.py (crear Person)
  ↓
apps/tasks/actions.py (encolar tasks)
  ↓
Celery workers ejecutan tareas en paralelo
```

**CLI:**
```
python src/cli/main.py person create --dni 12345678 --type student
  ↓
src/cli/commands/person.py
  ↓
src/use_cases/ (ejecuta directo, sin API)
```

**SAGA:**
```
crear_usuario (padre) orquesta:
├─ crear_usuario_teams (si falla → compensar)
├─ crear_usuario_moodle (si falla → compensar)
└─ crear_usuario_evelia (no crítica, sin API)
```

---

