# LUCY 2.0 - ESTRUCTURA COMPLETA DEL PROYECTO


```
Estructura física en disco          Niveles lógicos
═════════════════════════════════════════════════════════════

backend/
├── venv/                          (Virtual environment)
│
├── config/                        (Django config)
│   ├── settings.py
│   ├── urls.py
│   ├── celery.py
│   └── wsgi.py
│
├── apps/                          NIVEL 1: Django (ORM, REST)
│   ├── persons/
│   │   ├── models.py              # Django models (PersonDjangoModel)
│   │   ├── serializers.py         # DRF serializers
│   │   ├── views.py               # DRF views (APIView, ViewSet)
│   │   ├── urls.py
│   │   ├── admin.py
│   │   └── migrations/
│   │
│   ├── user_accounts/
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── urls.py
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
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── admin.py
│   │   └── migrations/
│   │
│   └── tasks/                     NIVEL 2: Celery (Orquestación)
│       ├── celery_app.py          # Configuración Celery
│       ├── actions.py             # Tareas Celery (envoltorios)
│       └── cleanup.py             # Tareas de limpieza
│
├── src/                           NIVEL 0: Clases puras (Clean Architecture)
│   ├── domain/
│   │   ├── enums.py               # Enums centralizados
│   │   ├── person.py              # Person, Student, Postgraduate, Civilian
│   │   ├── user_account.py        # UserAccount
│   │   ├── saga.py                # SagaStateData, ActionState
│   │   └── exceptions.py
│   │
│   ├── services/                  # Servicios a APIs externas
│   │   ├── base.py                # BaseService (circuit breaker)
│   │   ├── teams.py               # TeamsService
│   │   ├── moodle.py              # MoodleService
│   │   └── evelia.py              # EveliaService
│   │
│   ├── repositories/              # Abstracción de datos
│   │   ├── base.py
│   │   ├── person_repository.py
│   │   └── user_account_repository.py
│   │
│   ├── use_cases/                 # Orquestación lógica pura
│   │   ├── create_user.py         # SAGA padre
│   │   ├── create_user_teams.py   # Acción: crear Teams
│   │   ├── create_user_moodle.py  # Acción: crear Moodle
│   │   ├── create_user_evelia.py  # Acción: crear Evelia
│   │   └── sync_sial.py           # Sincronizar SIAL
│   │
│   ├── adapters/                  # Conexión a mundo real
│   │   ├── config.py              # ConfigLoader
│   │   ├── logger.py              # Logging setup
│   │   └── db.py                  # DB adapter
│   │
│   ├── cli/                       NIVEL 3: CLI (Interfaz de línea de comandos)
│   │   ├── main.py                # Entry point CLI
│   │   ├── commands/
│   │   │   ├── person.py          # CLI: crear persona
│   │   │   ├── actions.py         # CLI: ejecutar acciones
│   │   │   ├── health.py          # CLI: ver salud sistema
│   │   │   └── cleanup.py         # CLI: limpiar SAGAs
│   │   └── outputs.py             # Formatters (tabla, JSON)
│   │
│   └── tests/
│       ├── unit/
│       │   ├── test_person.py
│       │   ├── test_teams_service.py
│       │   └── test_saga_logic.py
│       ├── integration/
│       │   └── test_full_saga.py
│       └── fixtures/
│           └── sample_data.py
│
├── mocks/                         EXTRA: Mock APIs para testing
│   ├── teams_mock.py              # Mock Teams API
│   ├── moodle_mock.py             # Mock Moodle API
│   └── sial_mock.py               # Mock SIAL API
│
├── docker-compose.yml
├── .env.example
├── .env
├── requirements.txt
├── manage.py
├── pytest.ini
├── .gitignore
└── README.md
```

---

## NIVELES EXPLICADOS

### NIVEL 0: Clases Puras (`src/`)

```python
# src/domain/person.py
from dataclasses import dataclass
from src.domain.enums import PersonType, PersonStatus

@dataclass
class Person:
    """Entidad pura: sin Django, sin BD, sin APIs"""
    id: str
    dni: str
    nombre: str
    email_personal: str
    person_type: PersonType
    status: PersonStatus = PersonStatus.ACTIVE
    
    def validate(self):
        """Lógica de negocio pura"""
        if not self.dni:
            raise ValueError("DNI required")
```

**Característica:** No importa Django, no importa BD.

---

### NIVEL 1: Django (ORM, REST)

```python
# apps/persons/models.py
from django.db import models
from src.domain.enums import PersonType, PersonStatus

class Person(models.Model):
    """Modelo Django: mapea a BD"""
    PERSON_TYPE_CHOICES = [(p.value, p.name) for p in PersonType]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    dni = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=255)
    person_type = models.CharField(
        max_length=50,
        choices=PERSON_TYPE_CHOICES
    )
    
    def to_domain(self) -> 'src.domain.person.Person':
        """Convertir Django model → entidad pura"""
        from src.domain.person import Person as PersonDomain
        return PersonDomain(
            id=str(self.id),
            dni=self.dni,
            nombre=self.nombre,
            person_type=PersonType(self.person_type),
        )

# apps/persons/views.py
from rest_framework.decorators import api_view
from rest_framework.response import Response

@api_view(['POST'])
def crear_persona(request):
    """API REST: crear persona"""
    dni = request.data.get('dni')
    nombre = request.data.get('nombre')
    
    # Guardar en BD
    person = Person.objects.create(dni=dni, nombre=nombre)
    
    # Encolar tarea Celery
    from apps.tasks.actions import create_user_teams_task
    create_user_teams_task.delay(str(person.id))
    
    return Response({'status': 'queued', 'person_id': str(person.id)})
```

**Característica:** Interactúa con Django, BD, REST.

---

### NIVEL 2: Celery (Orquestación)

```python
# apps/tasks/actions.py
from celery import shared_task
from src.use_cases.create_user_teams import CreateUserTeamsUseCase
from apps.persons.models import Person
from src.services.teams import TeamsService
from src.repositories.person_repository import DjangoPersonRepository

@shared_task(bind=True, max_retries=3, queue='teams')
def create_user_teams_task(self, person_id: str):
    """Tarea Celery: ejecutar use case"""
    
    try:
        # 1. Inyectar dependencias
        teams_service = TeamsService(settings.TEAMS_CONFIG)
        person_repo = DjangoPersonRepository()
        
        # 2. Crear use case
        use_case = CreateUserTeamsUseCase(
            teams_service=teams_service,
            person_repo=person_repo,
        )
        
        # 3. Ejecutar (lógica pura)
        person_domain = person_repo.get_by_id(person_id)
        result = use_case.execute(person_domain)
        
        return result
    
    except Exception as exc:
        raise self.retry(exc=exc, countdown=60)
```

**Característica:** Inyecta dependencias, orquesta, llama use cases.

---

### NIVEL 3: CLI (Interfaz de línea de comandos)

```python
# src/cli/main.py
import click
from src.cli.commands.person import person_command
from src.cli.commands.actions import actions_command

@click.group()
def cli():
    """LUCY 2.0 CLI"""
    pass

cli.add_command(person_command)
cli.add_command(actions_command)

# src/cli/commands/person.py
import click

@click.group(name='person')
def person_command():
    """Manage persons"""
    pass

@person_command.command()
@click.option('--dni', required=True)
@click.option('--nombre', required=True)
@click.option('--email', required=True)
@click.option('--type', default='student', type=click.Choice(['student', 'postgraduate', 'civilian']))
def create(dni, nombre, email, type):
    """Create a person"""
    
    from src.domain.person import Person, Student, Postgraduate, Civilian
    from src.domain.enums import PersonType
    from src.repositories.person_repository import DjangoPersonRepository
    from src.adapters.config import ConfigLoader
    
    config = ConfigLoader.load()
    repo = DjangoPersonRepository()
    
    # Crear entidad
    if type == 'student':
        person = Student(
            id=str(uuid.uuid4()),
            dni=dni,
            nombre=nombre,
            email_personal=email,
        )
    else:
        # ... otros tipos
        pass
    
    # Guardar
    repo.create(person)
    
    click.echo(f"✓ Person created: {person.id}")

if __name__ == '__main__':
    cli()
```

**Uso:**
```bash
python src/cli/main.py person create --dni 12345678 --nombre "Juan" --type student
```

---

## FLUJOS DE DATOS

### Flujo 1: REST API

```
Request HTTP (POST /api/persons/)
    ↓
Django View (apps/persons/views.py)
    ↓
Inyectar dependencias
    ↓
Llamar use case (src/use_cases/)
    ↓
Uso case llama service (src/services/)
    ↓
Service accede a BD via repositorio
    ↓
Response JSON
```

### Flujo 2: Celery Task

```
apps/tasks/actions.py (tarea Celery)
    ↓
Inyectar dependencias
    ↓
Crear use case (src/use_cases/)
    ↓
Ejecutar (lógica pura)
    ↓
Guardar resultado en BD
    ↓
Registrar en auditoría
```

### Flujo 3: CLI

```
src/cli/main.py (entry point)
    ↓
src/cli/commands/person.py
    ↓
Crear entidad pura (src/domain/)
    ↓
Persistir en BD (via repositorio)
    ↓
Print resultado (click)
```

---

## MOCK APIs PARA TESTING

Crear carpeta `mocks/` para simular APIs externas:

```python
# mocks/teams_mock.py
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route('/v1.0/users', methods=['POST'])
def create_user():
    """Mock Teams API"""
    data = request.json
    
    return jsonify({
        'id': 'mock-user-id-123',
        'userPrincipalName': data['userPrincipalName'],
        'displayName': data['displayName'],
    }), 201

if __name__ == '__main__':
    app.run(port=5000, debug=True)
```

**Uso en tests:**

```python
# src/tests/integration/test_teams_mock.py
import requests

def test_create_teams_with_mock():
    """Test contra Teams API mock"""
    
    response = requests.post(
        'http://localhost:5000/v1.0/users',
        json={
            'userPrincipalName': 'juan@test.edu.ar',
            'displayName': 'Juan García',
        }
    )
    
    assert response.status_code == 201
    assert response.json()['id'] == 'mock-user-id-123'
```

---

## CÓMO EMPEZAR

### Paso 1: Crear estructura

```bash
cd backend

# Nivel 0: Clases puras
mkdir -p src/{domain,services,repositories,use_cases,adapters,cli/commands,tests}

# Nivel 1: Django
mkdir -p apps/{persons,user_accounts,audit,monitoring,tasks}

# Nivel 3: Mocks
mkdir -p mocks
```

### Paso 2: Crear archivos base

```bash
# src/domain/__init__.py
touch src/domain/{__init__,enums,person,user_account,saga,exceptions}.py

# src/services/__init__.py
touch src/services/{__init__,base,teams,moodle,evelia}.py

# src/repositories/__init__.py
touch src/repositories/{__init__,base,person_repository}.py

# src/use_cases/__init__.py
touch src/use_cases/{__init__,create_user,create_user_teams,create_user_moodle}.py

# src/cli/__init__.py
touch src/cli/{__init__,main,outputs}.py
touch src/cli/commands/{__init__,person,actions,health}.py

# apps structure
for app in persons user_accounts audit monitoring tasks; do
  touch apps/$app/{__init__,models,serializers,views,urls,admin}.py
done
```

### Paso 3: Crear primeros archivos clave

Empezar por:

1. **`src/domain/enums.py`** - Enums (PRIMERO)
2. **`src/domain/person.py`** - Entidades
3. **`apps/persons/models.py`** - Django models
4. **`config/settings.py`** - Django config
5. **`src/services/base.py`** - BaseService
6. **`src/use_cases/create_user.py`** - Orquestación

---

## PRÓXIMO PASO

**¿Empezamos a escribir código?**

Puedo crear en este orden:

1. ✅ `src/domain/enums.py` (ya está en ENUMS_CENTRALIZADOS.md)
2. ✅ `src/domain/person.py`
3. ✅ `apps/persons/models.py` (Django)
4. ✅ `config/settings.py`
5. ✅ `src/services/base.py`
6. ✅ `apps/tasks/celery_app.py`

