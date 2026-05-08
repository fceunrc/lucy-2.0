---
File: docs/CLI.md
Description: Referencia completa de CLI: setup, comandos, flujo típico, errores, desarrollo avanzado y troubleshooting.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
---

# LUCY 2.0 - CLI Commands

## Introducción

La CLI de LUCY 2.0 es una interfaz de línea de comandos construida con Click para ejecutar operaciones operativas sin levantar el servidor web de Django. Usa el mismo proyecto, settings, modelos Django y servicios de dominio que la API REST.

Usá la CLI cuando necesitás:

- Crear personas puntuales desde consola.
- Ejecutar acciones de provisioning de Teams o Moodle sin pasar por HTTP.
- Verificar rápidamente PostgreSQL, Redis y Celery.
- Automatizar tareas con scripts de shell.
- Diagnosticar entornos de desarrollo o staging.

Usá la API REST cuando necesitás:

- Integración desde otros sistemas.
- Operaciones HTTP desde frontend o servicios externos.
- Autenticación, permisos y contratos REST.
- Flujos interactivos o de usuario final.

Requisitos:

- Virtualenv activado con las dependencias instaladas.
- `.env` configurado.
- PostgreSQL disponible.
- Redis disponible para health checks y Celery.
- Podman o Docker corriendo con los servicios del proyecto.
- Migraciones aplicadas.

```bash
source venv/bin/activate
podman-compose up -d
python manage.py migrate
```

Si tu entorno no expone `python` en el `PATH`, ejecutá los comandos con `venv/bin/python`.

---

## Installation & Setup

La CLI no requiere instalación adicional. El entry point está en:

```text
src/cli/main.py
```

Ejecutar un comando:

```bash
python src/cli/main.py [comando]
```

Verificar que la CLI carga:

```bash
python src/cli/main.py --help
```

Salida esperada:

```text
Usage: lucy [OPTIONS] COMMAND [ARGS]...

  Lucy 2.0 operational CLI.

Options:
  --help  Show this message and exit.

Commands:
  accounts  Run user-account commands.
  actions  Run action-oriented commands.
  batch    Run batch provisioning commands.
  health   Run health-check commands.
  person   Run person-oriented commands.
```

Ver subcomandos:

```bash
python src/cli/main.py person --help
python src/cli/main.py accounts --help
python src/cli/main.py actions --help
python src/cli/main.py batch --help
python src/cli/main.py health --help
```

---

## Comandos Disponibles

### `person create`

Crea una persona en la base de datos usando el modelo Django `apps.persons.models.Person`.

La persona se valida primero con la entidad de dominio `src.domain.person.Person`, se guarda dentro de `transaction.atomic()` y queda marcada con `DataSource.CLI`.

Sintaxis:

```bash
python src/cli/main.py person create \
  --dni <dni> \
  --nombre <nombre> \
  --email <email> \
  --type <type>
```

Parámetros:

| Parámetro | Requerido | Valores | Descripción |
|-----------|-----------|---------|-------------|
| `--dni` | Sí | 7 a 9 dígitos | DNI único de la persona. El modelo soporta hasta 20 caracteres, pero la validación de dominio actual acepta DNI numérico de 7 a 9 dígitos. |
| `--nombre` | Sí | Texto no vacío | Nombre completo de la persona. |
| `--email` | Sí | Email válido | Email personal. Se valida por dominio y por `EmailField` de Django. |
| `--type` | Sí | `student`, `postgraduate`, `civilian` | Tipo de persona. Se convierte a `PersonType`. |

Validaciones:

- DNI numérico de 7 a 9 dígitos.
- DNI único en base de datos.
- Email con formato válido.
- Nombre no vacío.
- `--type` debe ser un valor de `PersonType`.

Output de éxito:

```text
✓ Person created: 550e8400-e29b-41d4-a716-446655440000
```

Output de error:

```text
Error: DNI ya existe: 12345678
```

Ejemplos:

```bash
python src/cli/main.py person create \
  --dni 12345678 \
  --nombre "Juan García" \
  --email "juan@unrc.edu.ar" \
  --type student
```

```bash
python src/cli/main.py person create \
  --dni 87654321 \
  --nombre "María López" \
  --email "maria@unrc.edu.ar" \
  --type postgraduate
```

Fuente de datos:

```text
DataSource.CLI
```

---

### `person list`

Lista personas existentes con filtros opcionales.

Sintaxis:

```bash
python src/cli/main.py person list [--type <type>] [--status <status>] [--limit <n>]
```

Parámetros:

| Parámetro | Requerido | Valores | Descripción |
|-----------|-----------|---------|-------------|
| `--type` | No | `student`, `postgraduate`, `civilian` | Filtra por tipo de persona. |
| `--status` | No | `active`, `suspended`, `deleted` | Filtra por estado. |
| `--limit` | No | Número entero | Máximo de filas. Default: `50`. |

Ejemplo:

```bash
python src/cli/main.py person list --type student --limit 20
```

---

### `person show`

Muestra una persona por UUID o DNI.

Sintaxis:

```bash
python src/cli/main.py person show --person-id <person_id>
python src/cli/main.py person show --dni <dni>
```

Validación:

- Debe indicarse exactamente uno de `--person-id` o `--dni`.

Ejemplo:

```bash
python src/cli/main.py person show --dni 12345678
```

---

### `actions create_user_teams`

Crea una cuenta de Microsoft Teams para una persona existente y persiste el resultado en `apps.user_accounts.models.UserAccount`.

La implementación actual instancia `TeamsService` con `TEAMS_GRAPH_API_URL` y `TEAMS_TOKEN` desde Django settings. El servicio del proyecto es testeable sin APIs reales: genera un `account_id` determinístico con el DNI y el nombre del servicio.

Sintaxis:

```bash
python src/cli/main.py actions create_user_teams --person-id <person_id>
```

Parámetros:

| Parámetro | Requerido | Valores | Descripción |
|-----------|-----------|---------|-------------|
| `--person-id` | Sí | UUID | ID de la persona obtenido desde `person create` o desde la BD. |

Requisitos:

- La persona debe existir.
- `TEAMS_GRAPH_API_URL` debe estar configurado.
- `TEAMS_TOKEN` debe estar configurado en `.env`.
- PostgreSQL debe estar disponible.

Validaciones:

- `Person` existe.
- La persona pasa validación de dominio.
- El servicio devuelve una cuenta de dominio válida.
- La cuenta se persiste con `service=ServiceType.TEAMS`.
- La restricción única `person + service` evita duplicados. El comando usa `update_or_create`, por lo que repetir la acción actualiza la cuenta existente en vez de crear otra fila.

Output de éxito:

```text
✓ Teams account created: 12345678-teams
```

Output de error:

```text
Error: Person no existe: 550e8400-e29b-41d4-a716-446655440000
```

Ejemplo:

```bash
python src/cli/main.py actions create_user_teams \
  --person-id 550e8400-e29b-41d4-a716-446655440000
```

Nota: ejemplos históricos del proyecto usan IDs como `a12345678`. La implementación actual de `TeamsService` devuelve `12345678-teams`.

---

### `actions create_user_moodle`

Crea una cuenta de Moodle para una persona existente y persiste el resultado en `apps.user_accounts.models.UserAccount`.

La implementación actual instancia `MoodleService` con `MOODLE_URL` y `MOODLE_TOKEN` desde Django settings. El servicio del proyecto es testeable sin APIs reales: genera un `account_id` determinístico con el DNI y el nombre del servicio.

Sintaxis:

```bash
python src/cli/main.py actions create_user_moodle --person-id <person_id>
```

Parámetros:

| Parámetro | Requerido | Valores | Descripción |
|-----------|-----------|---------|-------------|
| `--person-id` | Sí | UUID | ID de la persona. |

Requisitos:

- La persona debe existir.
- `MOODLE_URL` debe estar configurado.
- `MOODLE_TOKEN` debe estar configurado en `.env`.
- PostgreSQL debe estar disponible.

Validaciones:

- `Person` existe.
- La persona pasa validación de dominio.
- El servicio devuelve una cuenta de dominio válida.
- La cuenta se persiste con `service=ServiceType.MOODLE`.
- La restricción única `person + service` evita duplicados. El comando usa `update_or_create`, por lo que repetir la acción actualiza la cuenta existente en vez de crear otra fila.

Output de éxito:

```text
✓ Moodle account created: 12345678-moodle
```

Output de error:

```text
Error: Person no existe: 550e8400-e29b-41d4-a716-446655440000
```

Ejemplo:

```bash
python src/cli/main.py actions create_user_moodle \
  --person-id 550e8400-e29b-41d4-a716-446655440000
```

Nota: ejemplos históricos del proyecto usan IDs como `a12345678`. La implementación actual de `MoodleService` devuelve `12345678-moodle`.

---

### `accounts list`

Lista cuentas externas persistidas en `UserAccount`.

Sintaxis:

```bash
python src/cli/main.py accounts list [--person-id <person_id>] [--service <service>] [--limit <n>]
```

Parámetros:

| Parámetro | Requerido | Valores | Descripción |
|-----------|-----------|---------|-------------|
| `--person-id` | No | UUID | Filtra por persona. |
| `--service` | No | `teams`, `moodle`, `evelia` | Filtra por servicio. |
| `--limit` | No | Número entero | Máximo de filas. Default: `50`. |

Ejemplo:

```bash
python src/cli/main.py accounts list --service teams
```

---

### `batch provision_csv`

Procesa un CSV de aspirantes y crea personas/cuentas en lote.

Sintaxis:

```bash
python src/cli/main.py batch provision_csv --file aspirantes.csv
```

Formato requerido:

```csv
dni,nombre,email,type
12345678,Juan García,juan@unrc.edu.ar,student
```

Opciones:

| Parámetro | Default | Descripción |
|-----------|---------|-------------|
| `--file` | Requerido | Ruta del CSV. |
| `--teams / --skip-teams` | `--teams` | Crear u omitir cuenta Teams. |
| `--moodle / --skip-moodle` | `--moodle` | Crear u omitir cuenta Moodle. |
| `--continue-on-error / --stop-on-error` | `--continue-on-error` | Continuar u abortar ante errores por fila. |

Ejemplo:

```bash
python src/cli/main.py batch provision_csv --file aspirantes.csv --continue-on-error
```

---

### `health status`

Verifica la salud básica del sistema desde la CLI.

Sintaxis:

```bash
python src/cli/main.py health status
```

Parámetros: ninguno.

Verifica:

| Servicio | Check | Detalle OK |
|----------|-------|------------|
| PostgreSQL | Abre conexión Django y ejecuta `SELECT 1` | `Connected` |
| Redis | Conecta usando `CELERY_BROKER_URL` y ejecuta `PING` | `Ping successful` |
| Celery | Importa `config.celery.app` y carga módulos por defecto | `App loaded` |

Output:

```text
Service     Status  Details
----------  ------  ---------------
PostgreSQL  ✓ OK    Connected
Redis       ✓ OK    Ping successful
Celery      ✓ OK    App loaded
```

Ejemplo:

```bash
python src/cli/main.py health status
```

Si un servicio falla, la CLI muestra la fila con `✗ FAIL` y el detalle de la excepción.

---

## Flujo de Trabajo Típico

Paso 1: crear persona.

```bash
python src/cli/main.py person create \
  --dni 12345678 \
  --nombre "Juan" \
  --email "juan@unrc.edu.ar" \
  --type student
```

Salida:

```text
✓ Person created: 550e8400-e29b-41d4-a716-446655440000
```

Guardá el `person_id` de la salida.

Paso 2: crear cuenta Teams.

```bash
python src/cli/main.py actions create_user_teams \
  --person-id 550e8400-e29b-41d4-a716-446655440000
```

Salida:

```text
✓ Teams account created: 12345678-teams
```

Paso 3: crear cuenta Moodle.

```bash
python src/cli/main.py actions create_user_moodle \
  --person-id 550e8400-e29b-41d4-a716-446655440000
```

Salida:

```text
✓ Moodle account created: 12345678-moodle
```

Resultado: la persona queda registrada en `Person` y tiene cuentas asociadas en `UserAccount` para Teams y Moodle.

Verificar:

```bash
python src/cli/main.py person show --dni 12345678
python src/cli/main.py accounts list --person-id 550e8400-e29b-41d4-a716-446655440000
```

---

## Manejo de Errores Comunes

| Caso | Mensaje típico | Causa | Acción recomendada |
|------|----------------|-------|--------------------|
| DNI duplicado | `Error: DNI ya existe: 12345678` | Ya existe una persona con ese DNI. | Buscar la persona existente o usar otro DNI. |
| DNI inválido | `Error: DNI must contain 7 to 9 digits` | El DNI no cumple la validación de dominio. | Usar DNI numérico de 7 a 9 dígitos. |
| Email inválido | `Error: email_personal: Enter a valid email address.` | Django `EmailField` rechazó el formato. | Corregir el email. |
| Nombre vacío | `Error: Person name is required` | `nombre` quedó vacío o solo con espacios. | Enviar nombre completo. |
| Person no existe | `Error: Person no existe: <person_id>` | No hay `Person` con ese UUID o el UUID es inválido. | Verificar el ID generado por `person create`. |
| Token Teams faltante | `Service falla: TEAMS_TOKEN not configured in .env` | Configuración incompleta para Teams. | Definir `TEAMS_TOKEN` en `.env`. |
| Token Moodle faltante | `Service falla: MOODLE_TOKEN not configured in .env` | Configuración incompleta para Moodle. | Definir `MOODLE_TOKEN` en `.env`. |
| Redis no disponible | `Redis: ✗ FAIL` con detalle de conexión | Redis está apagado o `CELERY_BROKER_URL` apunta mal. | Levantar Redis con Podman y revisar `.env`. |
| PostgreSQL no disponible | `PostgreSQL: ✗ FAIL` con detalle de conexión | PostgreSQL está apagado o credenciales incorrectas. | Levantar PostgreSQL y revisar variables `DB_*`. |
| Celery no carga | `Celery: ✗ FAIL` con detalle de import | Error en settings, imports o autodiscovery. | Ejecutar `python manage.py check` y revisar `config/celery.py`. |

Nota: los mensajes exactos pueden variar según Django, PostgreSQL, Redis o el sistema operativo. La CLI siempre imprime el error en rojo y termina con código de salida `1` cuando falla un comando operativo.

---

## Desarrollo Avanzado

### Estructura

```text
src/cli/
├── __init__.py
├── main.py
├── outputs.py
└── commands/
    ├── __init__.py
    ├── actions.py
    ├── health.py
    └── person.py
```

Responsabilidades:

| Archivo | Responsabilidad |
|---------|-----------------|
| `main.py` | Entry point Click, bootstrap de `DJANGO_SETTINGS_MODULE`, registro de grupos. |
| `commands/person.py` | Comandos relacionados con `Person`. |
| `commands/actions.py` | Acciones de provisioning de cuentas externas. |
| `commands/health.py` | Checks operativos del sistema. |
| `outputs.py` | Tablas y helpers de presentación. |

### Agregar un Nuevo Comando

Crear o editar un módulo en `src/cli/commands/`.

```python
import click


@click.group(name="reports")
def reports_group() -> None:
    """Run reporting commands."""


@reports_group.command(name="summary")
def summary() -> None:
    """Print a summary report."""
    click.echo("Summary")
```

Registrar el grupo en `src/cli/main.py`:

```python
from src.cli.commands.reports import reports_group

lucy.add_command(reports_group)
```

Verificar:

```bash
python src/cli/main.py reports --help
python src/cli/main.py reports summary
```

### Inicializar Django en Comandos

Si un comando usa modelos, settings o conexiones Django, inicializá Django antes de importar modelos:

```python
import os


def _ensure_django() -> None:
    """Initialize Django if this command module is used outside main.py."""
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

    import django
    from django.apps import apps

    if not apps.ready:
        django.setup()
```

Después importá modelos dentro de la función:

```python
def list_people() -> None:
    """List people from the database."""
    _ensure_django()

    from apps.persons.models import Person

    for person in Person.objects.all():
        click.echo(person.nombre)
```

### Usar `outputs.py`

Para tablas simples:

```python
from src.cli.outputs import print_person


def show_person(person_id: str) -> None:
    """Print one person."""
    person = Person.objects.get(id=person_id)
    print_person(person)
```

Helpers disponibles:

| Función | Uso |
|---------|-----|
| `print_person(person_obj)` | Tabla de una persona. |
| `print_account(account_obj)` | Tabla de una cuenta externa. |
| `print_health(health_dict)` | Tabla de health checks. |

### Integrar con Services

Los comandos de `actions` usan services de `src/services/` y guardan el resultado en `UserAccount`.

Patrón recomendado:

```python
from django.conf import settings
from django.db import transaction

from apps.user_accounts.models import UserAccount
from src.domain.enums import ServiceType, UserAccountStatus
from src.services.teams import TeamsService


service = TeamsService(
    graph_api_url=settings.TEAMS_GRAPH_API_URL,
    token=settings.TEAMS_TOKEN,
)
domain_account = service.create_user(person.to_domain())

with transaction.atomic():
    account, created = UserAccount.objects.update_or_create(
        person=person,
        service=ServiceType.TEAMS.value,
        defaults={
            "account_id": domain_account.account_id,
            "status": UserAccountStatus.ACTIVE.value,
        },
    )
```

Para servicios nuevos, agregá el enum correspondiente en `src/domain/enums.py`, implementá el service y agregá un comando en `commands/actions.py`.

---

## Tips & Troubleshooting

Activar virtualenv:

```bash
source venv/bin/activate
```

Levantar infraestructura:

```bash
podman-compose up -d
```

Alternativa si usás el plugin nuevo de Podman:

```bash
podman compose up -d
```

Ver estado de contenedores:

```bash
podman ps
```

Ver logs de PostgreSQL y Redis:

```bash
podman logs lucy_postgres
podman logs lucy_redis
```

Verificar Django:

```bash
python manage.py check
```

Abrir shell Django:

```bash
python manage.py shell
```

Consultar personas desde shell:

```bash
python manage.py shell -c "from apps.persons.models import Person; print(list(Person.objects.values('id', 'dni', 'nombre')))"
```

Consultar cuentas desde shell:

```bash
python manage.py shell -c "from apps.user_accounts.models import UserAccount; print(list(UserAccount.objects.values('id', 'person_id', 'service', 'account_id')))"
```

Reset de base de datos local:

```bash
podman-compose down -v
podman-compose up -d
python manage.py migrate
```

Health check completo:

```bash
python src/cli/main.py health status
```

Debug rápido de imports CLI:

```bash
python -c "from src.cli.main import cli; print(cli.name, sorted(cli.commands))"
```

Cuando un comando falla, revisá en este orden:

1. `source venv/bin/activate`
2. `python manage.py check`
3. `podman ps`
4. `python src/cli/main.py health status`
5. `.env` y variables `DB_*`, `CELERY_BROKER_URL`, `TEAMS_TOKEN`, `MOODLE_TOKEN`
