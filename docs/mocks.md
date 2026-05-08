# Mock Services — LUCY 2.0

Servidor HTTP local que simula Microsoft Teams (Graph API), Moodle REST API y SIAL (UTI) para desarrollo y testing sin depender de los servicios reales.

---

## Estructura

```text
mocks/
├── __init__.py       # Vacío
├── base_mock.py      # BaseResponse y MockError
├── fixtures.py       # Storage compartido, tokens, generadores de datos
├── teams_mock.py     # Simula Microsoft Graph API
├── moodle_mock.py    # Simula Moodle REST API
├── sial_mock.py      # Simula SIAL (UTI)
└── server.py         # FastAPI app en localhost:8001
```

El storage es **en memoria**: el servidor arranca con estado limpio y 10 aspirantes de prueba pre-cargados en SIAL. El endpoint `/admin/reset` también reinicia el estado en caliente.

---

## Levantar el servidor

```bash
source venv/bin/activate

# Opción 1 — directamente
python mocks/server.py

# Opción 2 — con uvicorn (hot reload)
uvicorn mocks.server:app --host 0.0.0.0 --port 8001 --reload
```

Docs interactiva (Swagger UI): `http://localhost:8001/docs`

Verificar que está corriendo:

```bash
curl http://localhost:8001/health
# {"status": "ok", "services": ["teams", "moodle", "sial"]}
```

---

## Autenticación

### Teams y SIAL — Bearer token

Todas las rutas de Teams y SIAL requieren el header:

```
Authorization: Bearer <token>
```

Token inválido o ausente devuelve `401`.

### Moodle — wstoken en query string

Moodle usa el parámetro `wstoken` en la URL (comportamiento real de la API):

```
?wstoken=mock-moodle-token-xyz789&wsfunction=<nombre>
```

Token inválido devuelve `401`.

### Tokens de prueba

| Servicio | Token |
|----------|-------|
| Teams    | `mock-teams-token-abc123` |
| Moodle   | `mock-moodle-token-xyz789` |
| SIAL     | `mock-sial-token-def456` |

Definidos en `mocks/fixtures.py` → `VALID_TOKENS`.

---

## Endpoints

### Teams — Microsoft Graph API

Base path: `/teams/v1.0`

#### Crear usuario

```bash
curl -X POST http://localhost:8001/teams/v1.0/users \
  -H "Authorization: Bearer mock-teams-token-abc123" \
  -H "Content-Type: application/json" \
  -d '{
    "userPrincipalName": "jgarcia@uti.edu.ar",
    "displayName": "Juan García",
    "mailNickname": "jgarcia",
    "passwordProfile": { "password": "Temporal1234!" }
  }'
```

| Código | Motivo |
|--------|--------|
| `201`  | Usuario creado |
| `400`  | `userPrincipalName` duplicado |
| `401`  | Token inválido o ausente |

Respuesta `201`:
```json
{
  "id": "3fe694f1-...",
  "userPrincipalName": "jgarcia@uti.edu.ar",
  "displayName": "Juan García",
  "createdDateTime": "2026-05-08T10:00:00+00:00"
}
```

---

#### Obtener usuario

```bash
curl http://localhost:8001/teams/v1.0/users/{id} \
  -H "Authorization: Bearer mock-teams-token-abc123"
```

| Código | Motivo |
|--------|--------|
| `200`  | Usuario completo con `assignedLicenses` |
| `401`  | Token inválido |
| `404`  | No existe |

---

#### Actualizar usuario

```bash
curl -X PATCH http://localhost:8001/teams/v1.0/users/{id} \
  -H "Authorization: Bearer mock-teams-token-abc123" \
  -H "Content-Type: application/json" \
  -d '{ "jobTitle": "Estudiante", "department": "Ingeniería" }'
```

Campos editables: `displayName`, `jobTitle`, `mobilePhone`, `department`, `accountEnabled`.

| Código | Motivo |
|--------|--------|
| `204`  | Actualizado (sin cuerpo) |
| `401`  | Token inválido |
| `404`  | No existe |

---

#### Asignar licencia

```bash
curl -X POST http://localhost:8001/teams/v1.0/users/{id}/assignLicense \
  -H "Authorization: Bearer mock-teams-token-abc123" \
  -H "Content-Type: application/json" \
  -d '{ "addLicenses": [{ "skuId": "sku-office365-edu", "disabledPlans": [] }] }'
```

| Código | Motivo |
|--------|--------|
| `200`  | Usuario con la licencia agregada |
| `401`  | Token inválido |
| `404`  | Usuario no existe |

---

### Moodle — REST API

Base path: `/moodle/webservice/rest/server.php`

Token siempre como query param: `?wstoken=mock-moodle-token-xyz789`

#### Crear usuarios

```bash
curl -X POST "http://localhost:8001/moodle/webservice/rest/server.php?wsfunction=core_user_create_users&wstoken=mock-moodle-token-xyz789" \
  -H "Content-Type: application/json" \
  -d '{
    "users": [{
      "username": "jgarcia",
      "firstname": "Juan",
      "lastname": "García",
      "email": "jgarcia@uti.edu.ar",
      "auth": "manual"
    }]
  }'
```

| Código | Motivo |
|--------|--------|
| `200`  | Array con `[{id, username}]` creados |
| `400`  | `username` duplicado |
| `401`  | Token inválido |

---

#### Enrolar usuarios

```bash
curl -X POST "http://localhost:8001/moodle/webservice/rest/server.php?wsfunction=core_enrol_enrol_users&wstoken=mock-moodle-token-xyz789" \
  -H "Content-Type: application/json" \
  -d '{ "enrolments": [{ "userid": 1, "courseid": 2, "roleid": 5 }] }'
```

| Código | Motivo |
|--------|--------|
| `200`  | Cuerpo vacío `{}` (comportamiento real de Moodle) |
| `401`  | Token inválido |

---

#### Buscar usuarios por campo

```bash
curl "http://localhost:8001/moodle/webservice/rest/server.php?wsfunction=core_user_get_users_by_field&wstoken=mock-moodle-token-xyz789&field=username&values[]=jgarcia&values[]=alopez"
```

| Código | Motivo |
|--------|--------|
| `200`  | Array de usuarios que coinciden |
| `401`  | Token inválido |

---

### SIAL — Aspirantes

Base path: `/sial/api/aspirantes`

Todas las rutas requieren `Authorization: Bearer mock-sial-token-def456`.

#### Listar aspirantes

```bash
curl "http://localhost:8001/sial/api/aspirantes" \
  -H "Authorization: Bearer mock-sial-token-def456"

# Con filtro
curl "http://localhost:8001/sial/api/aspirantes?estado=activo" \
  -H "Authorization: Bearer mock-sial-token-def456"
```

| Código | Motivo |
|--------|--------|
| `200`  | `{ "count": N, "results": [...] }` |
| `401`  | Token inválido |

---

#### Obtener aspirante

```bash
curl http://localhost:8001/sial/api/aspirantes/12345678 \
  -H "Authorization: Bearer mock-sial-token-def456"
```

| Código | Motivo |
|--------|--------|
| `200`  | Datos del aspirante |
| `401`  | Token inválido |
| `404`  | No existe |

---

#### Crear aspirante

```bash
curl -X POST http://localhost:8001/sial/api/aspirantes \
  -H "Authorization: Bearer mock-sial-token-def456" \
  -H "Content-Type: application/json" \
  -d '{
    "dni": "12345678",
    "nombre": "Ana",
    "apellido": "López",
    "email": "ana.lopez1234@ejemplo.edu.ar",
    "estado": "activo"
  }'
```

| Código | Motivo |
|--------|--------|
| `201`  | Aspirante creado |
| `400`  | DNI faltante o duplicado |
| `401`  | Token inválido |

---

#### Actualizar aspirante

```bash
curl -X PUT http://localhost:8001/sial/api/aspirantes/12345678 \
  -H "Authorization: Bearer mock-sial-token-def456" \
  -H "Content-Type: application/json" \
  -d '{ "estado": "suspendido" }'
```

| Código | Motivo |
|--------|--------|
| `200`  | Aspirante actualizado |
| `401`  | Token inválido |
| `404`  | No existe |

---

### Admin

```bash
# Reset completo + re-seed SIAL con 10 aspirantes
curl -X POST http://localhost:8001/admin/reset
```

Limpia todos los stores (Teams, Moodle, SIAL) y re-siembra SIAL con 10 aspirantes frescos. Útil entre runs de tests de integración.

---

## Uso en tests unitarios

Los mocks se pueden usar directamente sin levantar el servidor:

```python
from mocks.fixtures import reset_storage, seed_sial, VALID_TOKENS
from mocks.teams_mock import TeamsMock
from mocks.moodle_mock import MoodleMock
from mocks.sial_mock import SialMock

TOKEN_T = VALID_TOKENS["teams"]
TOKEN_M = VALID_TOKENS["moodle"]
TOKEN_S = VALID_TOKENS["sial"]


def test_teams_401():
    reset_storage()
    r = TeamsMock().create_user("bad-token", "x@uti", "X", "x", {})
    assert r.status_code == 401


def test_teams_create_user():
    reset_storage()
    r = TeamsMock().create_user(
        TOKEN_T, "jgarcia@uti.edu.ar", "Juan García", "jgarcia", {"password": "T1!"}
    )
    assert r.status_code == 201
    assert r.ok
    assert r.json()["userPrincipalName"] == "jgarcia@uti.edu.ar"


def test_moodle_invalid_token():
    reset_storage()
    r = MoodleMock().create_users([{"username": "x"}], token="token-incorrecto")
    assert r.status_code == 401


def test_sial_crud():
    reset_storage()
    seed_sial()
    sial = SialMock()

    assert sial.list_aspirantes(TOKEN_S).json()["count"] == 10

    r = sial.create_aspirante(TOKEN_S, {"dni": "99887766", "nombre": "Test"})
    assert r.status_code == 201

    r = sial.update_aspirante(TOKEN_S, "99887766", {"estado": "suspendido"})
    assert r.json()["estado"] == "suspendido"

    assert sial.get_aspirante(TOKEN_S, "00000000").status_code == 404
```

### Uso con FastAPI TestClient

```python
from fastapi.testclient import TestClient
from mocks.server import app
from mocks.fixtures import VALID_TOKENS

def test_server():
    with TestClient(app) as client:  # el `with` activa el lifespan (reset + seed)
        r = client.get(
            "/sial/api/aspirantes",
            headers={"Authorization": f'Bearer {VALID_TOKENS["sial"]}'},
        )
        assert r.status_code == 200
        assert r.json()["count"] == 10
```

> El `with TestClient(app) as client:` es obligatorio para que el lifespan ejecute el reset+seed inicial.

### BaseResponse

Todos los métodos del mock devuelven un objeto `BaseResponse`:

| Atributo / Método | Descripción |
|---|---|
| `.status_code` | Código HTTP (200, 201, 204, 400, 401, 404, 500) |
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

```python
from mocks.fixtures import MOCK_COURSES
```
