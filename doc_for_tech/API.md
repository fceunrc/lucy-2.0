# LUCY 2.0 — API REST Reference

**Autor:** Carlos Dagorret  
**Fecha:** May/2026  
**Versión:** 2.0

## Base URL

```text
http://localhost:8000/dashboard/api
```

## Endpoints

### GET `/persons`

Lista de personas con paginación y filtros (`search`, `type`, `status`, `source`).

```json
{
  "count": 101,
  "next": "http://localhost:8000/dashboard/api/persons?page=2",
  "previous": null,
  "results": [
    {
      "id": "uuid",
      "dni": "20123123",
      "nombre": "Ana Díaz",
      "email_personal": "ana@unrc.edu.ar",
      "person_type": "student",
      "status": "active",
      "source": "sial",
      "created_at": "2026-05-09T18:11:31.561278-03:00",
      "accounts": []
    }
  ]
}
```

### GET `/metrics`

Métricas agregadas de personas, cuentas activas y errores en ventana temporal.

### GET `/health`

Estado de servicios internos/externos (DB, Redis, APIs integradas).

### GET `/audit`

Log de auditoría con filtros por DNI y rango de fechas (`date_from`, `date_to`).

### GET `/alerts`

Alertas críticas, warning e informativas para operación.

### PATCH `/accounts/{account_id}/status`

Cambio de estado de cuenta por servicio.

Request:

```json
{
  "status": "blocked"
}
```

Response:

```json
{
  "id": "uuid",
  "service": "teams",
  "status": "blocked",
  "message": "Status changed to blocked"
}
```

## Errores comunes

`400 Bad Request`

```json
{ "error": "status required" }
```

`404 Not Found`

```json
{ "error": "Account not found" }
```

---

-- by Carlos May/2026
