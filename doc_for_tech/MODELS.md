# LUCY 2.0 — Django Models Reference

**Autor:** Carlos Dagorret  
**Fecha:** May/2026  
**Versión:** 2.0

## Person

**Archivo:** `apps/persons/models.py`

Campos principales:
- `id` (UUID, PK)
  - `dni` (único)
  - `nombre`
  - `email_personal`
  - `person_type` (student, postgraduate, civilian)
  - `status` (active, suspended, deleted)
  - `source`
  - `created_at`, `updated_at`

Relaciones:
- 1:N con `UserAccount` mediante `accounts`
  - 1:N con `AuditLog` (nullable en log)

## UserAccount

**Archivo:** `apps/user_accounts/models.py`

Campos principales:
- `id` (UUID, PK)
  - `person` (FK -> Person)
  - `service` (teams, moodle, sial, evelia)
  - `account_id`
  - `status`
  - `created_at`, `updated_at`

Restricciones:
- unicidad por `(person, service)`

Comportamiento:
- validación de transiciones por servicio
  - método de cambio de estado con auditoría

## AuditLog

**Archivo:** `apps/audit/models.py`

Campos principales:
- `id` (UUID, PK)
  - `person` (FK nullable)
  - `action`
  - `details` (JSON)
  - `status` (success, failed)
  - `error_message`
  - `user` (FK nullable)
  - `created_at`

Objetivo:
- trazabilidad operativa y funcional de eventos

## SystemConfig

**Archivo:** `apps/dashboard/models.py`

Campos principales:
- `service`
  - `prefix`
  - `variable`
  - `suffix`
  - `domain`

Uso:
- configuración de generación de identificadores/cuentas por servicio.

---

-- by Carlos May/2026
