# LUCY 2.0 — Sistema Autónomo de Orquestación de Identidades

**Autor:** Carlos Dagorret  
**Fecha:** May/2026  
**Versión:** 2.0  
**Estado:** Production Ready

## Descripción

LUCY 2.0 es un sistema universitario para gestionar identidades a escala, integrando SIAL, Teams y Moodle, con soporte de asincronía vía Celery, monitoreo operativo y auditoría de eventos.

Características clave:
- Tabla de personas con búsqueda, filtros y paginación
- Gestión de estado de cuentas desde dashboard
- Métricas, health checks y alertas
- Auditoría de acciones
- CLI para operación y batch processing
- Mock APIs para desarrollo

## Stack Tecnológico

- Backend: Django, Django REST Framework, PostgreSQL, Redis, Celery
- Frontend: Vue 3, Vite, Tailwind CSS
- Testing: pytest
- Runtime: Python 3.14

## Estructura de documentación

- `ARCHITECTURE.md` — Arquitectura, decisiones y flujos
- `API.md` — Endpoints REST con ejemplos
- `CLI.md` — Referencia de comandos CLI
- `DEPLOYMENT.md` — Setup dev/prod y scaling
- `COMPONENTS.md` — Referencia de componentes Vue
- `MODELS.md` — Modelos Django y relaciones

## Quick Start

```bash
cd ~/work/lucy2
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
podman-compose up -d
python manage.py migrate
python manage.py populate_dashboard
cd frontend && npm install && npm run build && cd ..
python manage.py collectstatic --noinput
python manage.py runserver
```

Dashboard: `http://localhost:8000/dashboard/`

## API Endpoints (resumen)

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/dashboard/api/persons` | Personas con paginación/filtros |
| GET | `/dashboard/api/metrics` | Métricas del sistema |
| GET | `/dashboard/api/health` | Estado de servicios |
| GET | `/dashboard/api/audit` | Log de auditoría |
| GET | `/dashboard/api/alerts` | Alertas operativas |
| PATCH | `/dashboard/api/accounts/{id}/status` | Cambio de estado de cuenta |

## Testing

```bash
pytest tests/ -v
pytest tests/ --cov=src --cov=apps --cov-report=html
```

---

-- by Carlos May/2026
