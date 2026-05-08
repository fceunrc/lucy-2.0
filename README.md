# LUCY 2.0 - Sistema de Orquestación de Identidades Universitarias

Sistema híbrido Django + Clean Architecture para gestionar identidades en Microsoft Teams, Moodle y otros servicios.

Procesa 1500+ aspirantes en 1 día con auditoría completa, monitoreo en tiempo real y resiliencia garantizada.

---

## ¿Qué es LUCY?

LUCY integra:

- SIAL (Sistema Académico) → Source of truth
- Microsoft Teams → Cuentas y licencias
- Moodle → Enrolamiento en cursos
- Evelia → Integración futura
- Email → Notificaciones

Características:

- Orquestación automática (SAGA pattern)
- Circuit breaker (resilencia a fallos)
- Enums centralizados (sin typos)
- Auditoría completa
- API REST + CLI commands
- Async tasks (Celery)
- PostgreSQL + Redis

---

## Arquitectura

```text
LUCY 2.0 (Hybrid)
│
├─ NIVEL 0: src/ (Clean Architecture)
│  ├─ domain/       → Entidades, enums, excepciones
│  ├─ services/     → Servicios (Teams, Moodle, etc)
│  ├─ repositories/ → Abstracción de datos
│  ├─ use_cases/    → Orquestación
│  ├─ adapters/     → Configuración, logging
│  ├─ cli/          → Comandos CLI
│  └─ tests/        → Tests
│
├─ NIVEL 1: apps/ (Django - ORM, REST, Admin)
│  ├─ persons/      → Modelo Person
│  ├─ user_accounts/→ Cuentas en servicios
│  └─ tasks/        → Celery tasks
│
├─ NIVEL 2: config/ (Django Config + Celery)
│  ├─ settings.py
│  ├─ urls.py
│  ├─ celery.py
│  └─ wsgi.py
│
└─ NIVEL 3: Infrastructure
   ├─ docker-compose.yml
   ├─ requirements.txt
   └─ .env.example
```

---

## Stack

| Componente | Versión |
|------------|----------|
| Python | 3.14.4 |
| Django | 5.2 LTS |
| DRF | 3.14.0 |
| PostgreSQL | 16 |
| Redis | 7 |
| Celery | 5.3.4 |
| Podman/Docker | Latest |

---

## Setup

### Linux (Ubuntu 26.04)

```bash
git clone https://github.com/fceunrc/lucy-2.0.git
cd lucy-2.0

python3.14 -m venv venv
source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env

podman-compose up -d
sleep 15

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

### macOS

```bash
brew install python@3.14
brew install --cask docker

git clone https://github.com/fceunrc/lucy-2.0.git
cd lucy-2.0

python3.14 -m venv venv
source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env

docker-compose up -d
sleep 15

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

### Windows (WSL2)

```bash
wsl --install

git clone https://github.com/fceunrc/lucy-2.0.git
cd lucy-2.0

python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env

docker-compose up -d
sleep 15

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

---

## Desarrollo

### REST API

```bash
source venv/bin/activate
python manage.py runserver
```

- Admin: http://localhost:8000/admin
- API Persons: http://localhost:8000/api/v1/persons/
- API Accounts: http://localhost:8000/api/v1/accounts/

### Celery Worker

```bash
source venv/bin/activate
celery -A config.celery worker --loglevel=info
```

### Celery Beat

```bash
source venv/bin/activate
celery -A config.celery beat --loglevel=info
```

### Mock Services

Servidor local que simula Teams, Moodle y SIAL sin tocar los servicios reales.
Documentación completa: [docs/mocks.md](docs/mocks.md)

```bash
# Levantar el servidor en localhost:8001
python mocks/server.py

# Verificar
curl http://localhost:8001/health

# Reset del storage en caliente
curl -X POST http://localhost:8001/admin/reset
```

Los mocks también se usan directamente en tests unitarios sin servidor:

```python
from mocks.teams_mock import TeamsMock
from mocks.fixtures import reset_storage, VALID_TOKENS

reset_storage()
r = TeamsMock().create_user(VALID_TOKENS["teams"], "juan@uti.edu.ar", "Juan", "juan", {})
assert r.status_code == 201
```

---

### CLI

Documentación completa:

- [CLI Reference](docs/CLI.md)
- [CLI Examples](docs/CLI_EXAMPLES.md)
- [Mock Services](docs/mocks.md)

```bash
python src/cli/main.py person create --dni 12345678 --nombre "Juan" --email "juan@unrc.edu.ar" --type student
python src/cli/main.py actions create_user_teams --person-id 550e8400-e29b-41d4-a716-446655440000
python src/cli/main.py health status
```

### Tests

```bash
pytest
pytest --cov=src --cov=apps
pytest src/tests/unit/
```

### Linting

```bash
black src/ apps/ config/
flake8 src/ apps/ config/
mypy src/
```

---

## Base de Datos

Credenciales (.env):

```env
DB_NAME=lucy_dev
DB_USER=lucy_dev
DB_PASSWORD=lucy_dev
DB_HOST=localhost
DB_PORT=5432
```

Conectar:

```bash
psql -U lucy_dev -d lucy_dev -h localhost
```

Migraciones:

```bash
python manage.py makemigrations persons user_accounts
python manage.py migrate
python manage.py showmigrations
```

---

## Configuración (.env)

```env
DEBUG=True
SECRET_KEY=dev-secret-key-change-in-production
ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=lucy_dev
DB_USER=lucy_dev
DB_PASSWORD=lucy_dev
DB_HOST=localhost
DB_PORT=5432

REDIS_HOST=localhost
REDIS_PORT=6379
CELERY_BROKER_URL=redis://localhost:6379/0

TEAMS_GRAPH_API_URL=https://graph.microsoft.com/v1.0
TEAMS_TOKEN=your-token-here

MOODLE_URL=https://your-moodle.edu.ar
MOODLE_TOKEN=your-token-here

EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
```

---

## Debugging

```bash
python manage.py shell
python manage.py check
tail -f logs/django.log
```

---

## Performance (Feb 28: 1500 aspirantes)

| Métrica | Valor |
|----------|--------|
| Throughput | ~50 aspirantes/minuto |
| Latencia (Teams) | ~2.3s |
| Latencia (Moodle) | ~1.8s |
| Timeout | 5s |
| Reintentos | 3 automáticos |
| Circuit Breaker | OPEN después de 5 fallos |

Health check:

```bash
curl http://localhost:8000/api/v1/health/
```

---

## Producción

```bash
docker build -t lucy:latest .
docker-compose -f docker-compose.prod.yml up -d
gunicorn config.wsgi:application --bind 0.0.0.0:8000
```

---

## Licencia

MIT License - Universidad Nacional de Río Cuarto

Última actualización: Mayo 2026 | v2.0.0
