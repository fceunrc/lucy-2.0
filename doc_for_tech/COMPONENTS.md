# LUCY 2.0 — Vue Components Reference

**Autor:** Carlos Dagorret  
**Fecha:** May/2026  
**Versión:** 2.0

## PersonasSection.vue

**Path:** `frontend/src/components/PersonasSection.vue`  
**Rol:** Componente contenedor (estado, carga y coordinación)

- Estado principal: `persons`, `total`, `currentPage`, `loading`, `expandedRows`, filtros
- Métodos: `loadPersons`, `onFilter`, `toggleRow`, `changeStatus`, `prevPage`, `nextPage`
- Usa:
  - `PersonasFilters.vue`
  - `PersonasTable.vue`

## PersonasFilters.vue

**Path:** `frontend/src/components/personas/PersonasFilters.vue`

Props:
- `search`, `typeFilter`, `statusFilter`, `sourceFilter`
- `typeOptions`, `statusOptions`, `sourceOptions`

Events:
- `update:search`
- `update:typeFilter`
- `update:statusFilter`
- `update:sourceFilter`
- `filter`
- `clear`

## PersonasTable.vue

**Path:** `frontend/src/components/personas/PersonasTable.vue`

Props:
- `persons`
- `loading`
- `expandedRows`

Events:
- `toggle-row` (personId)
- `change-status` (accountId, newStatus)

## PersonasExpanded.vue

**Path:** `frontend/src/components/personas/PersonasExpanded.vue`

Props:
- `person`

Events:
- `change-status` (accountId, newStatus)

## Otros componentes principales

- `MetricasSection.vue`: métricas y refresco periódico.
- `HealthSection.vue`: estado de servicios.
- `AuditoriaSection.vue`: listado de auditoría con filtros.
- `AlertasSection.vue`: alertas y contador de severidad.

---

-- by Carlos May/2026
