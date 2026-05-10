# LUCY 2.0 — Arquitectura General

**Autor:** Carlos Dagorret  
**Fecha:** May/2026  
**Versión:** 2.0

## Decisiones de diseño

1. Clean/Hexagonal para aislar dominio de frameworks e integraciones.
2. Backend Django + DRF para API y administración operativa.
3. Frontend Vue 3 + Tailwind para UI modular de dashboard.
4. Celery + Redis para workflows asincrónicos y procesamiento batch.
5. Auditoría orientada a trazabilidad (sin borrado físico de eventos).

## Estructura principal

```text
apps/
  persons/
  user_accounts/
  dashboard/
    api/
    templates/
  audit/
  monitoring/

src/
  domain/
  services/
  repositories/
  use_cases/
  cli/
```

## Flujo: Gestión de personas

1. UI/CLI envía solicitud.
2. Backend valida y persiste entidad.
3. Se registran eventos en auditoría.
4. Procesos asincrónicos completan provisión de cuentas.

## Flujo: Cambio de estado de cuenta

1. Dashboard invoca `PATCH /dashboard/api/accounts/{id}/status`.
2. Backend valida transición según servicio.
3. Persiste nuevo estado.
4. Genera registro de auditoría.
5. Frontend refresca listado.

## Estado y lifecycle

- Person: `active -> suspended -> deleted`
- UserAccount:
  - Teams: `active <-> blocked <-> suspended`
  - Moodle: `active <-> inactive`
  - SIAL: `active -> graduated | abandoned`

## Modelado y operación

- Separación de responsabilidades por app.
- Endpoints del dashboard en módulos API pequeños.
- Frontend dividido en contenedor + subcomponentes.
- Formateadores utilitarios desacoplados en módulos.

## Escalabilidad

- Índices en tablas de alta consulta.
- Cache temporal para métricas.
- Workers Celery ajustados a CPU/cola.
- Multiproceso de app server en producción.

---

-- by Carlos May/2026
