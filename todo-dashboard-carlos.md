---
File: docs/DASHBOARD.md
Description: Admin Dashboard para LUCY 2.0. Visualizar personas, servicios, auditoría y alertas. VueJS frontend.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
---

# LUCY 2.0 - ADMIN DASHBOARD

## Visión General

Dashboard administrativo para visualizar:
- **Todas las personas** en el sistema (no se pueden editar)
- **Salud de servicios** (Teams, Moodle, SIAL)
- **Auditoría completa** (quién hizo qué, cuándo)
- **Alertas** (errores, latencia alta, servicios caídos)

**Axioma de integridad:**
- Fuente de verdad: UTI/Formularios externos
- Nadie puede tocar datos personales (salvo autorizados)
- Cambios de UTI → enviar email → corregir después en sistema

## Tabla de Personas (Principal)

| ID | DNI | Nombre | Email | Tipo | Status | Fuente |
|---|---|---|---|---|---|---|
| 1 | 12345678 | Juan García | juan@unrc.edu.ar | Student | Active | SIAL |
| 2 | 87654321 | María López | maria@unrc.edu.ar | Postgraduate | Active | SIAL |
| 3 | 11111111 | Carlos P. | carlos@unrc.edu.ar | Civilian | Active | CLI |

**Funcionalidades:**
- Búsqueda por DNI
- Filtro por tipo (Student, Postgraduate, Civilian)
- Filtro por status (Active, Suspended, Deleted)
- Filtro por fuente (SIAL, CLI, Form, etc)
- Paginación
- Vista de detalles (cuentas Teams/Moodle asociadas)

## Métricas (Real-time)

Total de Personas: 1,234
- Students: 900
- Postgraduates: 200
- Civilians: 134

Cuentas Creadas:
- Teams: 1,100
- Moodle: 1,050
- SIAL: 1,234 (100%)

Errores (últimas 24h): 12
- Teams: 8
- Moodle: 3
- SIAL: 1

## Salud de Servicios

| Servicio | Estado | Detalles |
|---|---|---|
| PostgreSQL | ✓ OK | Connected \| 0.2ms |
| Redis | ✓ OK | Ping OK \| 0.1ms |
| Teams API | ✓ OK | Last check 2 min ago |
| Moodle API | ✓ OK | Last check 5 min ago |
| SIAL API | ⚠ SLOW | Response time 3.2s (> 2s threshold) |

## Auditoría

Últimas acciones (filtrable por fecha, usuario, acción, resultado):

| Hora | Usuario | Acción | Resultado |
|---|---|---|---|
| 12:45 | admin@unrc.edu.ar | person.create (dni=12345678) | SUCCESS |
| 12:44 | admin@unrc.edu.ar | actions.create_user_teams | FAILED |
| 12:43 | admin@unrc.edu.ar | actions.create_user_moodle | SUCCESS |
| 12:42 | admin@unrc.edu.ar | batch.provision_csv | RUNNING |
| 12:30 | admin@unrc.edu.ar | person.sync_sial | SUCCESS |

## Alertas

🔴 CRÍTICO
- Teams API down (30 min)
- 15 errores en últimas 2h

🟡 ADVERTENCIA
- Moodle latencia 2.8s (threshold: 2s)
- Queue de Celery con 50 tareas pendientes
- Persona sin cuenta Teams: dni=11111111

ℹ️ INFO
- Batch provision_csv completado (1500 personas, 98% success)
- Sincronización SIAL completada (50 nuevas personas)

## Conjuntos y Filtros Anidados

Búsquedas complejas (WHERE anidados):

Personas que:
- Tipo = Student AND
- Status = Active AND
- Fuente = SIAL AND
- Tiene cuenta Teams = SI AND
- Tiene cuenta Moodle = NO

Resultado: 234 personas

Ejemplos:
- Students SIN cuenta Moodle
- Civiles que vinieron de CLI
- Personas con ERROR en Teams pero OK en Moodle
- Suspendidas que no son de SIAL

## Tecnología

**Frontend:** VueJS 3 (pionero en UNRC)
**Backend:** Django REST API
**BD:** PostgreSQL
**Real-time:** WebSocket o polling via AJAX

## URLs

| Endpoint | Método | Descripción |
|---|---|---|
| /dashboard/ | GET | Main dashboard |
| /dashboard/api/persons | GET | Personas (con filtros) |
| /dashboard/api/metrics | GET | Métricas |
| /dashboard/api/health | GET | Salud servicios |
| /dashboard/api/audit | GET | Auditoría (filtrable) |
| /dashboard/api/alerts | GET | Alertas |

## Flujo de Datos

PostgreSQL
  ↓
Django ORM (apps/persons, apps/user_accounts, apps/audit)
  ↓
DRF Serializers
  ↓
Vue componentes (tabla, gráficos, filtros)
  ↓
Browser (admin ve todo en tiempo real)


## Tecnlogía

Conclusión: PrimeVue + Vue 3
