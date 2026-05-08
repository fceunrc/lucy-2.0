# Mock Services — LUCY 2.0

Servidor HTTP local que simula Microsoft Teams (Graph API), Moodle REST API y SIAL (UTI) para desarrollo y testing sin depender de los servicios reales.

---

## Estructura

```text
mocks/
├── __init__.py       # Exporta las clases principales
├── base_mock.py      # BaseResponse y MockError
├── fixtures.py       # Storage compartido, tokens, generadores de datos
├── teams_mock.py     # Simula Microsoft Graph API
├── moodle_mock.py    # Simula Moodle REST API
├── sial_mock.py      # Simula SIAL (UTI)
└── server.py         # Flask app en localhost:8001
```

El storage es **en memoria**: cada reinicio limpia el estado. El endpoint `/admin/reset` también lo limpia en caliente.

---

## Levantar el servidor

```bash
source venv/bin/activate
python mocks/server.py
```

El servidor arranca en `http://localhost:8001` y pre-carga 10 aspirantes de prueba en SIAL.

Para verificar que está corriendo:

```bash
curl http://localhost:8001/health
# {"services": ["teams", "moodle", "sial"], "status": "ok"}
```

---

## Tokens de prueba

| Servicio | Token |
|----------|-------|
| Moodle   | `mock-moodle-token-xyz789` |
| Teams    | `mock-teams-token-abc123` |
| SIAL     | `mock-sial-token-def456` |

Definidos en `mocks/fixtures.py` → `VALID_TOKENS`.

---

## Endpoints

### Teams — Microsoft Graph API

Base path: `/teams/v1.0`

#### Crear usuario

```
POST /teams/v1.0/users
Content-Type: application/json

{
  "userPrincipalName": "jgarcia@uti.edu.ar",
  "displayName": "Juan García",
  "mailNickname": "jgarcia",
  "passwordProfile": { "password": "Temporal1234!" }
}
```

Respuesta `201`:
```json
{
  "id": "3fe694f1-...",
  "userPrincipalName": "jgarcia@uti.edu.ar",
  "displayName": "Juan García",
  "createdDateTime": "2026-05-08T10:00:00+00:00"
}
```

Error `400` si `userPrincipalName` ya existe.

---

#### Obtener usuario

```
GET /teams/v1.0/users/{id}
```

Respuesta `200`: usuario completo con `assignedLicenses`.
Error `404` si no existe.

---

#### Actualizar usuario

```
PATCH /teams/v1.0/users/{id}
Content-Type: application/json

{ "jobTitle": "Estudiante", "department": "Ingeniería" }
```

Campos editables: `displayName`, `jobTitle`, `mobilePhone`, `department`, `accountEnabled`.
Respuesta `204` sin cuerpo.

---

#### Asignar licencia

```
POST /teams/v1.0/users/{id}/assignLicense
Content-Type: application/json

{
  "addLicenses": [{ "skuId": "sku-office365-edu", "disabledPlans": [] }]
}
```

Respuesta `200`: usuario con la licencia agregada.
Error `404` si el usuario no existe.

---

### Moodle — REST API

Base path: `/moodle/webservice/rest/server.php`

El token va en el query string: `?wstoken=mock-moodle-token-xyz789&wsfunction=<nombre>`

#### Crear usuarios

```
POST /moodle/webservice/rest/server.php?wsfunction=core_user_create_users&wstoken=<token>
Content-Type: application/json

{
  "users": [
    {
      "username": "jgarcia",
      "firstname": "Juan",
      "lastname": "García",
      "email": "jgarcia@uti.edu.ar",
      "auth": "manual"
    }
  ]
}
```

Respuesta `200`:
```json
[{ "id": 87016, "username": "jgarcia" }]
```

Error si `username` ya existe (código `invalidparameter`).

---

#### Enrolar usuarios

```
POST /moodle/webservice/rest/server.php?wsfunction=core_enrol_enrol_users&wstoken=<token>
Content-Type: application/json

{
  "enrolments": [
    { "userid": 1, "courseid": 2, "roleid": 5 }
  ]
}
```

Respuesta `200`: cuerpo vacío (comportamiento real de Moodle).

---

#### Buscar usuarios por campo

```
GET /moodle/webservice/rest/server.php
  ?wsfunction=core_user_get_users_by_field
  &wstoken=<token>
  &field=username
  &values[]=jgarcia
  &values[]=alopez
```

Respuesta `200`: array de usuarios que coinciden.

---

Token inválido en cualquier endpoint devuelve:
```json
{ "exception": "moodle_exception", "errorcode": "invalidtoken", "message": "..." }
```

---

### SIAL — Aspirantes

Base path: `/sial/api/aspirantes`

#### Listar aspirantes

```
GET /sial/api/aspirantes
GET /sial/api/aspirantes?estado=activo
```

Respuesta `200`:
```json
{ "count": 10, "results": [ ... ] }
```

---

#### Obtener aspirante

```
GET /sial/api/aspirantes/{dni}
```

Respuesta `200`: datos del aspirante.
Error `404` si no existe.

---

#### Crear aspirante

```
POST /sial/api/aspirantes
Content-Type: application/json

{
  "dni": "12345678",
  "nombre": "Ana",
  "apellido": "López",
  "email": "ana.lopez1234@ejemplo.edu.ar",
  "estado": "activo"
}
```

Respuesta `201`: aspirante creado.
Error `400` si DNI faltante o duplicado.

---

#### Actualizar aspirante

```
PUT /sial/api/aspirantes/{dni}
Content-Type: application/json

{ "estado": "suspendido" }
```

Respuesta `200`: aspirante actualizado.
Error `404` si no existe.

---

### Admin

#### Reset completo

```
POST /admin/reset
```

Limpia todos los stores (Teams, Moodle, SIAL) y re-siembra SIAL con 10 aspirantes frescos. Útil entre runs de tests de integración.

---

## Uso en tests unitarios

Los mocks también se pueden usar directamente en tests sin levantar el servidor Flask:

```python
from mocks.fixtures import reset_storage, seed_sial, VALID_TOKENS
from mocks.teams_mock import TeamsMock
from mocks.moodle_mock import MoodleMock
from mocks.sial_mock import SialMock

def test_teams_create_user():
    reset_storage()
    teams = TeamsMock()

    r = teams.create_user(
        user_principal_name="jgarcia@uti.edu.ar",
        display_name="Juan García",
        mail_nickname="jgarcia",
        password_profile={"password": "Test1234!"},
    )

    assert r.status_code == 201
    assert r.ok
    assert r.json()["userPrincipalName"] == "jgarcia@uti.edu.ar"

def test_moodle_invalid_token():
    reset_storage()
    moodle = MoodleMock()

    r = moodle.create_users([{"username": "x"}], token="token-incorrecto")

    assert r.status_code == 200
    assert r.json()["errorcode"] == "invalidtoken"

def test_sial_crud():
    reset_storage()
    seed_sial()
    sial = SialMock()

    r = sial.list_aspirantes()
    assert r.json()["count"] == 10

    r = sial.create_aspirante({"dni": "99887766", "nombre": "Test"})
    assert r.status_code == 201

    r = sial.update_aspirante("99887766", {"estado": "suspendido"})
    assert r.json()["estado"] == "suspendido"
```

### BaseResponse

Todos los métodos del mock devuelven un objeto `BaseResponse`:

| Atributo / Método | Descripción |
|---|---|
| `.status_code` | Código HTTP (200, 201, 204, 400, 404, 500) |
| `.ok` | `True` si `status_code < 400` |
| `.json()` | Cuerpo parseado como dict / list / None |
| `.text` | Cuerpo serializado como string JSON |
| `.headers` | Dict con `Content-Type` y headers adicionales |

---

## Datos de ejemplo (fixtures)

```python
from mocks.fixtures import generate_dni, generate_aspirante, generate_aspirantes

print(generate_dni())
# "43821097"

print(generate_aspirante("12345678"))
# {"dni": "12345678", "nombre": "Juan", "apellido": "García", ...}

aspirantes = generate_aspirantes(n=5)
# lista de 5 dicts con DNIs únicos
```

---

## Cursos disponibles (MOCK_COURSES)

| id | shortname | fullname |
|----|-----------|----------|
| 1  | CS101     | Introducción a la Informática |
| 2  | MAT201    | Matemática Discreta |
| 3  | POO301    | Programación Orientada a Objetos |

Importar con: `from mocks.fixtures import MOCK_COURSES`
