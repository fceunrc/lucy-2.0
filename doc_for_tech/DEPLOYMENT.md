# LUCY 2.0 — Deployment Guide

**Autor:** Carlos Dagorret  
**Fecha:** May/2026  
**Versión:** 2.0

## Entorno de desarrollo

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

Opcional (mocks):

```bash
uvicorn mocks.server:app --port 8001
```

## Producción (base)

1. Imagen de app Python (gunicorn).
2. Base PostgreSQL gestionada.
3. Redis para broker/cache.
4. Reverse proxy (Nginx o ingress).
5. Recolección de estáticos y variables de entorno seguras.

## Variables de entorno recomendadas

```bash
DEBUG=False
SECRET_KEY=<secret>
ALLOWED_HOSTS=<hosts>
DATABASE_URL=postgresql://user:pass@db:5432/lucy2
CELERY_BROKER_URL=redis://redis:6379/0
MOCK_SERVER_URL=http://mocks:8001
```

## Escalado

- App server: workers por CPU.
- Celery: concurrencia acorde a carga IO/CPU.
- DB: índices y pool de conexiones.
- Cache de métricas de lectura frecuente.

## Backups

```bash
pg_dump -U <user> lucy2 > backup_$(date +%Y%m%d_%H%M%S).sql
```

---

-- by Carlos May/2026
