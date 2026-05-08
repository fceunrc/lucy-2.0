# LUCY 2.0 - SETUP DESARROLLO: Docker vs Local


---

## OPCIÓN A: "Docker para infraestructura, Local para código" (RECOMENDADO)

```
LOCAL (tu máquina)              DOCKER (contenedores)
═══════════════════════════════════════════════════════════

Python 3.11                     PostgreSQL 15
├─ Django runserver             Redis (Celery broker)
├─ Celery worker                Flower (monitoreo)
├─ uvicorn (opcional)
└─ CLI

Archivos: src/, apps/
Editar código → reload automático
Debuggear: pdb, print, etc
```

**Ventajas:**
- ✅ Editar código → reload automático (sin rebuild Docker)
- ✅ Debuggear con breakpoints (pdb)
- ✅ Django shell fácil
- ✅ Tests rápidos
- ✅ Cambios inmediatos

**Desventajas:**
- ❌ Instalar Python, PostgreSQL localmente
- ❌ Manejar versiones

---

## OPCIÓN B: "Todo en Docker"

```
LOCAL (mínimo)                  DOCKER (todo)
═════════════════════════════════════════════════════════

Editor (VS Code)                Django + Celery + PostgreSQL + Redis
terminal                        (en una imagen o multiple containers)
```

**Ventajas:**
- ✅ Mismo entorno dev/prod
- ✅ Reproducible en cualquier máquina
- ✅ Sin problemas de versiones locales

**Desventajas:**
- ❌ Editar código → rebuild/restart Docker (lento)
- ❌ Debuggear difícil
- ❌ Django shell más complicado
- ❌ Hot reload problemático

---

## OPCIÓN C: "Docker con volúmenes" (Hibrido)

```
LOCAL                           DOCKER (con volúmenes montados)
═════════════════════════════════════════════════════════

Tu código (src/, apps/)  ←→     Django runserver
Editor                          (lee archivos locales en tiempo real)
terminal                        PostgreSQL
                                Redis
```

**Ventajas:**
- ✅ Código local (editable)
- ✅ Servicios aislados (Docker)
- ✅ Hot reload funciona
- ✅ Reproducible

**Desventajas:**
- ⚠️ Volúmenes pueden ser lentos en macOS/Windows
- ⚠️ Performance a veces variable

---

## MI RECOMENDACIÓN: OPCIÓN A

**Por qué:**

1. **Desarrollo rápido:** Cambias código → refresh
2. **Debuggeo fácil:** `pdb` funciona bien
3. **Tests rápidos:** `pytest` corre en 5 segundos
4. **Simple:** Menos capas de complejidad
5. **Realista:** Cuando deploys, tendrás todo en Docker anyway

**Drawback:** Necesitas PostgreSQL + Redis localmente. Pero:
- PostgreSQL: brew install postgresql (macOS) o apt install (Linux)
- Redis: brew install redis (macOS) o apt install (Linux)
- O... usa la opción C con Docker.

---

## SETUP RECOMENDADO: OPCIÓN A (Local dev)

### 1. Requerimientos locales

```bash
# macOS
brew install python@3.11
brew install postgresql
brew install redis

# Ubuntu/Debian
sudo apt install python3.11 python3.11-venv python3.11-dev
sudo apt install postgresql postgresql-contrib
sudo apt install redis-server

# Verificar versiones
python3.11 --version
psql --version
redis-cli --version
```

---

### 2. Setup carpeta proyecto

```bash
# Crear proyecto
mkdir lucy
cd lucy

# Crear virtual env
python3.11 -m venv venv

# Activar
source venv/bin/activate  # macOS/Linux
# o
venv\Scripts\activate  # Windows

# Pip upgrade
pip install --upgrade pip

# Instalar requerimientos (que crearemos)
pip install -r requirements.txt
```

---

### 3. Base de datos PostgreSQL

```bash
# Crear DB
createdb lucy_dev

# Crear usuario
createuser lucy_dev -P  # Te pide contraseña: 'lucy_dev'

# Conectar
psql -U lucy_dev -d lucy_dev

# Salir
\q
```

**O en settings.py:**

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'lucy_dev',
        'USER': 'lucy_dev',
        'PASSWORD': 'lucy_dev',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

---

### 4. Redis local

```bash
# Iniciar Redis
redis-server

# Verificar (en otra terminal)
redis-cli ping
# Output: PONG
```

---

### 5. Celery (en otra terminal)

```bash
# Activar venv
source venv/bin/activate

# Iniciar worker
celery -A config.celery worker --loglevel=info

# Otra terminal: Beat (scheduler)
celery -A config.celery beat --loglevel=info

# Otra terminal: Flower (monitoreo)
celery -A config.celery flower
# http://localhost:5555
```

---

### 6. Django

```bash
# Activar venv
source venv/bin/activate

# Migraciones
python manage.py migrate

# Crear superuser
python manage.py createsuperuser

# Runserver
python manage.py runserver

# http://localhost:8000
# http://localhost:8000/admin
```

---

## ESTRUCTURA DESARROLLO LOCAL

```
Terminal 1: Django
$ python manage.py runserver
Listening on http://localhost:8000

Terminal 2: Celery Worker
$ celery -A config.celery worker --loglevel=info
Waiting for tasks...

Terminal 3: Celery Beat
$ celery -A config.celery beat --loglevel=info
Scheduler ready

Terminal 4: Flower
$ celery -A config.celery flower
Listening on http://localhost:5555

Terminal 5: Redis
$ redis-server
Ready to accept connections

Terminal 6: Python shell (opcional)
$ python manage.py shell
>>>
```

---

## ALTERNATIVA: OPCIÓN C (Docker + Local)

Si prefieres no instalar localmente:

```bash
# docker-compose.yml
version: '3.9'

services:
  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: lucy_dev
      POSTGRES_USER: lucy_dev
      POSTGRES_PASSWORD: lucy_dev
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

  flower:
    image: mher/flower:2.0
    ports:
      - "5555:5555"
    environment:
      CELERY_BROKER_URL: redis://redis:6379/0
      CELERY_RESULT_BACKEND: redis://redis:6379/0
    depends_on:
      - redis

volumes:
  postgres_data:
  redis_data:
```

**Uso:**

```bash
# Iniciar servicios
docker-compose up -d

# Verificar
docker-compose ps

# Logs
docker-compose logs -f postgres
docker-compose logs -f redis

# Parar
docker-compose down
```

**Luego local:**

```bash
# Activar venv
source venv/bin/activate

# Django (conecta a PostgreSQL en localhost:5432)
python manage.py runserver

# Celery (conecta a Redis en localhost:6379)
celery -A config.celery worker
```

---

## MI RECOMENDACIÓN FINAL

### Para ahora (desarrollo):

**OPCIÓN C: Docker para PostgreSQL + Redis**

```
Razón:
- PostgreSQL/Redis: complicado instalar localmente (especialmente macOS)
- Django/Celery: fácil local, reload rápido
- Balance perfecto: infraestructura aislada, código editable
```

**Setup:**

```bash
# 1. Crear docker-compose.yml (arriba)
docker-compose up -d

# 2. Crear venv local
python3.11 -m venv venv
source venv/bin/activate

# 3. Instalar requerimientos
pip install -r requirements.txt

# 4. Migraciones
python manage.py migrate

# 5. Runserver
python manage.py runserver

# 6. En otra terminal: Celery
celery -A config.celery worker

# 7. En otra terminal: Flower
celery -A config.celery flower
```

**Resultado:**
- ✅ Editas código → reload automático
- ✅ PostgreSQL + Redis aislados en Docker
- ✅ Debuggeo fácil
- ✅ Tests rápidos
- ✅ Reproducible

---

## ARCHIVOS A CREAR

### `docker-compose.yml`

```yaml
version: '3.9'

services:
  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: ${DB_NAME:-lucy_dev}
      POSTGRES_USER: ${DB_USER:-lucy_dev}
      POSTGRES_PASSWORD: ${DB_PASSWORD:-lucy_dev}
    ports:
      - "${DB_PORT:-5432}:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${DB_USER:-lucy_dev}"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    ports:
      - "${REDIS_PORT:-6379}:6379"
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  flower:
    image: mher/flower:2.0
    ports:
      - "5555:5555"
    environment:
      CELERY_BROKER_URL: ${CELERY_BROKER_URL:-redis://redis:6379/0}
      CELERY_RESULT_BACKEND: ${CELERY_RESULT_BACKEND:-redis://redis:6379/0}
    depends_on:
      redis:
        condition: service_healthy

volumes:
  postgres_data:
  redis_data:
```

### `.env.example`

```env
# Database
DB_NAME=lucy_dev
DB_USER=lucy_dev
DB_PASSWORD=lucy_dev
DB_HOST=localhost
DB_PORT=5432

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# Django
DEBUG=True
SECRET_KEY=your-secret-key-here-dev-only
ALLOWED_HOSTS=localhost,127.0.0.1

# Services
TEAMS_GRAPH_API_URL=https://graph.microsoft.com/v1.0
TEAMS_TOKEN=your-teams-token
MOODLE_URL=https://your-moodle-url
MOODLE_TOKEN=your-moodle-token

# Email
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SENDER_EMAIL=your-email@gmail.com
SENDER_PASSWORD=your-password
```

### `requirements.txt`

```
# Django
Django==4.2.7
djangorestframework==3.14.0
django-cors-headers==4.3.1
django-environ==0.21.0

# Database
psycopg2-binary==2.9.9

# Celery & async
celery==5.3.4
redis==5.0.1

# Services
requests==2.31.0
httpx==0.25.2

# Database ORM
sqlalchemy==2.0.23

# CLI
click==8.1.7
click-shell==2.1

# Logging & monitoring
python-json-logger==2.0.7

# Testing
pytest==7.4.3
pytest-django==4.7.0
pytest-cov==4.1.0
factory-boy==3.3.0

# Code quality
black==23.12.0
flake8==6.1.0
isort==5.13.2
mypy==1.7.1

# Development
python-dotenv==1.0.0
```

---

## CHECKLIST SETUP

```bash
☐ Crear carpeta lucy
☐ Crear docker-compose.yml
☐ Crear .env.example
☐ Crear requirements.txt
☐ Crear venv local
☐ Instalar requerimientos (pip install -r requirements.txt)
☐ docker-compose up -d (PostgreSQL + Redis)
☐ python manage.py migrate
☐ python manage.py createsuperuser
☐ python manage.py runserver (Terminal 1)
☐ celery -A config.celery worker (Terminal 2)
☐ celery -A config.celery flower (Terminal 3)
☐ Visitar http://localhost:8000
☐ Visitar http://localhost:8000/admin
☐ Visitar http://localhost:5555 (Flower)
```

---

docker-compose.yml + requirements.txt + .env.example

