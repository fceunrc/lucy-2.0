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


---
File: docs/DASHBOARD_COMPLETE.md
Description: Dashboard administrativo completo. Refactorización Vue CDN → Vite. Personas, métricas, health, auditoría, alertas.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
---
 
# LUCY 2.0 - ADMIN DASHBOARD (COMPLETE)
 
## Visión General
 
Dashboard administrativo con Vue 3 + Vite + PrimeVue 4.
 
**Características:**
- Tabla de personas (DataTable, filtros, paginación server-side)
- Métricas en tiempo real
- Health check de servicios
- Auditoría completa
- Alertas
## Arquitectura
 
### Frontend (Vite)
 
```
frontend/
├── src/
│   ├── main.js              # Setup Vue + PrimeVue
│   ├── App.vue              # Tabs principal
│   ├── api/dashboard.js     # Calls a Django API
│   ├── utils/formatters.js  # Helpers
│   └── components/
│       ├── PersonasSection.vue    # DataTable con filtros
│       ├── MetricasSection.vue    # 6 cards
│       ├── HealthSection.vue      # Estado servicios
│       ├── AuditoriaSection.vue   # Audit log
│       └── AlertasSection.vue     # Alertas
└── vite.config.js           # Proxy a Django
```
 
### Backend (Django)
 
```
apps/dashboard/
├── views.py              # API endpoints
├── serializers.py        # Serializadores
├── urls.py
├── templates/dashboard/
│   └── index.html        # Solo punto de entrada
└── management/commands/
    └── populate_dashboard.py
```
 
## Endpoints Django
 
| Endpoint | Método | Descripción |
|---|---|---|
| /dashboard/ | GET | Página principal |
| /dashboard/api/persons | GET | Lista personas (filtrable, paginada) |
| /dashboard/api/metrics | GET | Métricas agregadas |
| /dashboard/api/health | GET | Estado de servicios |
| /dashboard/api/audit | GET | Auditoría (paginada) |
| /dashboard/api/alerts | GET | Lista de alertas |
 
## Cómo Ejecutar
 
### Development
 
**Terminal 1: Django**
```bash
cd ~/work/lucy2
source venv/bin/activate
podman-compose up -d
python manage.py runserver
```
 
**Terminal 2: Populate DB (una sola vez)**
```bash
cd ~/work/lucy2
source venv/bin/activate
python manage.py populate_dashboard
```
 
**Terminal 3: Vite Frontend**
```bash
cd ~/work/lucy2/frontend
source ~/.nvm/nvm.sh
npm install
npm run dev
```
 
**Abrir:** http://localhost:5173
 
### Production Build
 
```bash
cd ~/work/lucy2/frontend
npm run build
```
 
Genera `dist/` con assets optimizados.
 
## Componentes Vue
 
### PersonasSection.vue
 
DataTable de PrimeVue con:
- Columnas: DNI, Nombre, Email, Tipo, Status, Fuente
- Filtros: búsqueda DNI (en vivo), tipo (select), status (select), fuente (select)
- Paginación lazy (server-side con Django)
- Row expansion para mostrar cuentas Teams/Moodle
- Loading state durante requests
- Tags coloreados para tipo, status y servicios
### MetricasSection.vue
 
6 Cards mostrando:
- Total de personas
- Estudiantes (students)
- Postgrado (postgraduates)
- Cuentas Teams
- Cuentas Moodle
- Errores (últimas 24h)
Refresh automático cada 60s.
 
### HealthSection.vue
 
Tabla de estado de servicios:
- PostgreSQL
- Redis
- Teams API
- Moodle API
- SIAL API
Colores: ✓ OK (verde), ✗ FAIL (rojo), ⚠ SLOW (amarillo).
 
Refresh cada 10s.
 
### AuditoriaSection.vue
 
DataTable con audit logs:
- Columnas: Hora, Usuario, Acción, DNI, Resultado
- Filtros: fecha, acción
- Paginación server-side
- Búsqueda por DNI
### AlertasSection.vue
 
Lista de alertas:
- Severidad: CRÍTICO (rojo), ADVERTENCIA (amarillo), INFO (azul)
- Mensaje + timestamp
- Refresh cada 30s
- Contador de alertas en header
## Stack Técnico
 
| Componente | Versión |
|---|---|
| Vue | ^3 |
| Vite | ^5 |
| @vitejs/plugin-vue | ^5 |
| PrimeVue | ^4 |
| Axios | ^1 |
| Django | 5.2 LTS |
| PostgreSQL | 16 |
| Redis | 7 |
| Node.js | ≥18.18 |
| npm | ≥8 |
 
## Notas Técnicas
 
**Proxy:** Vite redirige `/dashboard/api` a `http://localhost:8000/dashboard/api` internamente. No hardcodees :8000 en frontend.
 
**CORS:** Ya habilitado en Django settings con `django-cors-headers`.
 
**Theme:** PrimeVue Aura (default en v4). Importado vía `@primeuix/themes`.
 
**Bundle Size:** ~787KB sin minify. Con gzip: ~183KB.
 
**Entorno:** Node virtualizado con nvm. `source ~/.nvm/nvm.sh && nvm use 24`.
 
## Troubleshooting
 
| Problema | Solución |
|---|---|
| Cannot GET /dashboard/ | Verificar Django en http://localhost:8000 |
| API calls retornan 404 | Revisar vite.config.js proxy y confirmar Django corriendo |
| PrimeVue no carga | Revisar imports en main.js y package.json ≥primevue@4 |
| Node incompatible | Usar `nvm use 24` (o versión ≥18.18) |
| npm install falla | Usar `npm install --legacy-peer-deps` |
| Build muy grande | Considerar dynamic imports para componentes pesados |
 
## Próximos Pasos
 
1. Integración real Teams/Moodle (cuando tengas tokens)
2. Build y deploy para producción
3. Servir desde Nginx o Django staticfiles
4. Cache y optimizaciones de performance
5. Tests e2e para dashboard
## Deploy Production
 
### Opción 1: Nginx
 
```nginx
location /dashboard {
  root /path/to/lucy2/frontend/dist;
}
location /dashboard/api {
  proxy_pass http://localhost:8000;
}
```
 
### Opción 2: Django Staticfiles (futuro)
 
```bash
# Build frontend
cd frontend && npm run build
 
# Copiar a Django
cp -r frontend/dist/* apps/dashboard/static/dashboard/
 
# Collect
python manage.py collectstatic
 
# Servir desde Django
DEBUG = False
STATIC_ROOT = "staticfiles/"
```
 
## Referencias
 
- Vue ~~3~~ 44444444444444444444444444444444444444444444 : https://vuejs.org
- Vite: https://vitejs.dev
- PrimeVue: https://primevue.org
- Django REST: https://www.django-rest-framework.org

---

## Licencia

MIT License - Universidad Nacional de Río Cuarto

Última actualización: Mayo 2026 | v2.0.0
