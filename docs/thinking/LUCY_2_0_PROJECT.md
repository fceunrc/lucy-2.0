# LUCY 2.0 - Identity Orchestration System
## Real Project Specification

**Author:** Carlos  
**Status:** Design Phase → Ready for Implementation  
**Stack:** PHP/Laravel + Vue.js + Redis + PostgreSQL  
**Platform:** VPS DonWeb (4 cores, 64GB RAM)

---

## 1. WHAT IS LUCY 2.0?

Lucy is an **autonomous identity orchestration system** that:

1. **Ingests** student data from multiple sources (SIAL API, Forms, Admin)
2. **Processes** asynchronously via configurable cron jobs and queues
3. **Orchestrates** account creation/suspension across Teams, Moodle
4. **Manages** lifecycle: new student → active → suspended (1yr+ inactive) → deletion
5. **Provides** admin dashboard for configuration, monitoring, auditing

**Key principle:** Lucy runs autonomously. Admin configures policies + monitors via dashboard.

---

## 2. DATA SOURCES & LIFECYCLE

### 2.1 Student States

```
PRESCRIPTO (preregistered)
    ↓
ASPIRANTE (applicant) → might not pay/enroll
    ↓
ALUMNO REAL (registered) → enters Teams/Moodle
    ↓ [1+ year inactive]
SUSPENDIDO (soft delete)
    ↓ [admin action]
ELIMINADO (hard delete - rare)
```

### 2.2 Data Sources

| Source | Type | Contains | Frequency |
|--------|------|----------|-----------|
| **SIAL API** | Sistema oficial | Alumnos reales, transcripts | Configurable (hourly/daily) |
| **Formulario** | Web form | Extensión, Postgrado preinscritos | On-submit |
| **Admin Manual** | Dashboard button | Edge cases, corrections | Ad-hoc |

### 2.3 User Types & Routing

- **ALUMNOS FACULTAD:** Source = SIAL → Teams + Moodle
- **POSTGRADO:** Source = Form/SIAL → Teams + Moodle (special handling)
- **EXTENSION:** Source = Form → Teams + Moodle (external email domain possible)
- **ESPECIALES:** Source = Manual → Custom routing

---

## 3. ARCHITECTURE OVERVIEW

```
┌─────────────────────────────────────────────────────────────────┐
│                         LUCY 2.0                                │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  DATA INGESTION LAYER                                           │
│  ├─ SIAL API Connector (polling, diff detection)               │
│  ├─ Form Processor (preregistration → aspirant)                │
│  └─ Admin API (manual overrides)                               │
│                                                                 │
│  QUEUE & ORCHESTRATION LAYER                                   │
│  ├─ Student Processor (ingestion → validation)                 │
│  ├─ Lifecycle Manager (1yr inactivity detection)               │
│  ├─ Teams Queue (account create/suspend/delete)                │
│  ├─ Moodle Queue (enroll/suspend/unenroll)                     │
│  ├─ Email Queue (send credentials)                             │
│  └─ Retry Logic (exponential backoff, deadletter queue)        │
│                                                                 │
│  ADMIN LAYER                                                    │
│  ├─ Configuration (cron schedules, thresholds)                 │
│  ├─ Dashboard (real-time queue status, audit log)              │
│  ├─ ABM (student corrections, bulk actions)                    │
│  └─ Password Reset (verify email, send via Lucy)               │
│                                                                 │
│  AUDIT & PERSISTENCE                                            │
│  ├─ Audit Log (timestamp, action, student, result, error)      │
│  └─ State DB (current state of each student)                   │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 4. CRON & QUEUE CONFIGURATION (Admin Defined)

**CRITICAL REQUIREMENT:** 1500 aspirantes must process in 1 day (Feb 28).

Admin configures everything via UI. No code changes needed.

### 4.1 Configuration Stored in DB

```sql
CREATE TABLE cron_config (
    id UUID PRIMARY KEY,
    name VARCHAR(100) UNIQUE,
    enabled BOOLEAN DEFAULT true,
    cron_expression VARCHAR(100),
    sial_min_date DATE,
    sial_max_date DATE,
    sial_student_types JSON,
    sial_batch_size INT,
    teams_workers INT,
    moodle_workers INT,
    email_batch_size INT,
    max_students_per_run INT,
    last_run_at TIMESTAMP,
    last_run_stats JSON,
    created_at TIMESTAMP
);
```

### 4.2 Admin Configuration UI

Simple form where admin defines:
- When to run (cron expression)
- What to query (date range, student types)
- How to scale (worker threads, batch sizes)
- Special dates (Feb 28 aspirantes)

### 4.3 Performance Scaling for Feb 28

**Normal day:**
- Teams workers: 5 | Moodle workers: 3
- Result: ~100 students/min

**Feb 28 (CRITICAL):**
- Teams workers: 10 | Moodle workers: 5
- Batch size: 250 (smaller = faster)
- SIAL Sync: every 5 min (vs normal 15 min)
- Result: ~250 students/min = **1500 in 6 minutes**

Admin pre-configures this. Lucy auto-applies on Feb 28.

### 4.4 Real-Time Dashboard (WebSocket)

While processing, dashboard streams live updates via WebSocket:

```
Teams:      [ ████████░░░░░░░ ] 523/1500 (35%)
            Rate: 8.5 students/sec | ETA: 2m 18s

Moodle:     [ ██████░░░░░░░░░░░ ] 515/1500 (34%)
            Rate: 7.2 students/sec | ETA: 2m 52s

Errors:     2 in last 5 min (0.38%)
            Teams: "API rate limit" (will retry)
            Email: "Invalid domain" (⚠️ needs manual fix)
```

No polling. True streaming updates.

---

## 5. QUEUE SYSTEM (Redis + Laravel Jobs)

### 5.1 Job Classes

```php
// Jobs that Lucy dispatcher runs

Jobs\SialSyncJob              // Consult SIAL API, queue results
Jobs\ProcessStudentJob        // Validate student data, route to correct queues
Jobs\Teams\CreateAccountJob
Jobs\Teams\SuspendAccountJob
Jobs\Teams\DeleteAccountJob
Jobs\Moodle\EnrollJob
Jobs\Moodle\SuspendEnrollJob
Jobs\Moodle\UnenrollJob
Jobs\Email\SendCredentialsJob
Jobs\Lifecycle\SuspendInactiveJob
Jobs\AdminAction\PasswordResetJob
```

### 5.2 Job Flow Example

```
Admin clicks "Sync SIAL now"
    ↓
SialSyncJob queued
    ↓
Fetch from SIAL API (min_date → today, batch_size=500)
    ↓
For each student: ProcessStudentJob queued
    ↓
ProcessStudentJob:
  - Validate student data
  - Check if new/existing
  - If new:
    - Queue Teams\CreateAccountJob
    - Queue Moodle\EnrollJob
    - Queue Email\SendCredentialsJob
  - If suspended (inactive 1yr):
    - Queue Teams\SuspendAccountJob
    - Queue Moodle\SuspendEnrollJob
    ↓
Each job executes (retries on failure)
    ↓
Audit log records: timestamp, job, student_id, success/fail, error_type
```

### 5.3 Retry & Deadletter

```php
// Job config
protected $tries = 3;
protected $backoff = [60, 300, 900];  // 1m, 5m, 15m

// On final failure:
→ Log to deadletter queue (admin sees "Action required")
→ Email admin: "X jobs failed, manual review needed"
→ Audit: "FAILED: Teams API timeout for student_123"
```

---

## 6. DATA MODEL (PostgreSQL)

### 6.1 Core Tables

```sql
-- Students
CREATE TABLE students (
    id UUID PRIMARY KEY,
    dni VARCHAR(20) UNIQUE NOT NULL,
    email_personal VARCHAR(255),
    email_institucional VARCHAR(255),
    nombre VARCHAR(255),
    tipo_alumno ENUM('alumno_real', 'postgrado', 'extension', 'especial'),
    source ENUM('sial', 'form', 'manual'),
    estado ENUM('prescripto', 'aspirante', 'alumno', 'suspendido', 'eliminado'),
    last_active_at TIMESTAMP,  -- For inactivity detection
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    deleted_at TIMESTAMP  -- Soft delete
);

-- External accounts
CREATE TABLE student_accounts (
    id UUID PRIMARY KEY,
    student_id UUID REFERENCES students,
    platform ENUM('teams', 'moodle'),
    account_id VARCHAR(255),  -- User ID in Teams/Moodle
    status ENUM('active', 'suspended', 'deleted'),
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

-- Audit log
CREATE TABLE audit_log (
    id UUID PRIMARY KEY,
    student_id UUID REFERENCES students,
    action VARCHAR(100),  -- 'create_teams', 'enroll_moodle', 'suspend', 'password_reset'
    platform VARCHAR(50),  -- 'teams', 'moodle', 'email', 'system'
    status ENUM('success', 'failed', 'pending'),
    error_type VARCHAR(100),  -- 'api_timeout', 'invalid_email', 'duplicate_account'
    error_message TEXT,
    admin_user_id UUID,  -- Who triggered this (if manual)
    job_id VARCHAR(255),  -- Laravel job ID for tracing
    created_at TIMESTAMP
);

-- Configuration
CREATE TABLE cron_config (
    id UUID PRIMARY KEY,
    job_name VARCHAR(100) UNIQUE,  -- 'sial_sync', 'lifecycle_check'
    enabled BOOLEAN DEFAULT true,
    cron_expression VARCHAR(100),  -- "*/30 * * * *"
    min_date DATE,
    max_date DATE,
    batch_size INT DEFAULT 500,
    last_run_at TIMESTAMP,
    last_run_status ENUM('success', 'failed'),
    updated_at TIMESTAMP
);

-- Queue status (denormalized for dashboard)
CREATE TABLE queue_status (
    id UUID PRIMARY KEY,
    job_type VARCHAR(100),  -- 'teams_create', 'moodle_enroll'
    total_pending INT,
    total_failed INT,
    total_completed INT,
    last_updated_at TIMESTAMP
);
```

---

## 7. ADMIN DASHBOARD (Vue.js)

### 7.1 Main Views

**1. Configuration**
```
┌─────────────────────────────────────┐
│ Cron Jobs Configuration             │
├─────────────────────────────────────┤
│                                     │
│ [ ] SIAL Sync                       │
│     Schedule: Every 30 min          │
│     Batch Size: 500                 │
│     [Edit] [Test Run] [Disable]     │
│                                     │
│ [ ] Lifecycle Check                 │
│     Schedule: Daily 2 AM            │
│     Inactivity: 365 days            │
│     Action: Suspend                 │
│     [Edit] [Test Run] [Disable]     │
│                                     │
│ Queue Thresholds:                   │
│     Teams parallel: 5               │
│     Moodle parallel: 3              │
│     [Save Changes]                  │
│                                     │
└─────────────────────────────────────┘
```

**2. Real-Time Status**
```
┌─────────────────────────────────────┐
│ Queue Status (Live)                 │
├─────────────────────────────────────┤
│                                     │
│ Teams Create      [████░░] 45/50    │
│ Teams Suspend     [██░░░░░] 2/10    │
│ Moodle Enroll     [███████] 50/50 ✓ │
│ Email Send        [████░░░] 30/40   │
│                                     │
│ Failed Jobs: 3 (last 24h)           │
│ ⚠️  Password Reset Job (Teams API)  │
│                                     │
│ [View Audit Log] [Retry Failed]     │
│                                     │
└─────────────────────────────────────┘
```

**3. Audit Log**
```
┌─────────────────────────────────────────────────────┐
│ Recent Actions                                      │
├─────────────────────────────────────────────────────┤
│ 2026-05-07 10:30  a[12345678]  TEAMS_CREATE  ✓    │
│ 2026-05-07 10:31  a[12345679]  MOODLE_ENROLL  ✓   │
│ 2026-05-07 10:32  a[12345680]  EMAIL_SEND  ✗      │
│                   ↳ Error: Invalid email domain    │
│ 2026-05-07 10:45  a[12345681]  SUSPEND  ✓         │
│                   [Admin: carlos, Reason: 1yr+]    │
│                                                     │
│ [Filter by status] [Filter by platform]            │
│ [Export as CSV]                                     │
│                                                     │
└─────────────────────────────────────────────────────┘
```

**4. Student Management**
```
┌─────────────────────────────────────┐
│ Student Search & Actions            │
├─────────────────────────────────────┤
│ Search: [a12345678    ] [🔍]         │
│                                     │
│ ✓ Juan García (a12345678)           │
│   Email: juan@unrc.edu.ar           │
│   Type: Alumno Real                 │
│   State: Active (last active 1d ago)│
│   Teams: ✓ Active                   │
│   Moodle: ✓ Enrolled (3 courses)    │
│                                     │
│   [Reset Password] [Suspend]        │
│   [Force Sync] [Delete]             │
│                                     │
│ Recent Actions:                     │
│   - 2026-04-15: ENROLLED (Cálculo)  │
│   - 2026-04-20: PASSWORD_RESET      │
│                                     │
└─────────────────────────────────────┘
```

**5. Password Reset Flow**
```
┌──────────────────────────────────────┐
│ Password Reset Request               │
├──────────────────────────────────────┤
│ Student: a[12345678] Juan García     │
│ Request Type:                        │
│   ○ Email (personal inbox)           │
│   ◉ Personal Email Verification      │
│                                      │
│ Step 1: Send verification code       │
│   Email: [juan.garcia@gmail.com    ] │
│   [Send Code]                        │
│                                      │
│ Step 2: Admin verifies (in email)    │
│   Code: [123456]                     │
│   [Verify & Generate Password]       │
│                                      │
│ Step 3: Send to student              │
│   Password: [tmp_xxxx_2026]          │
│   Method: Email + SMS (if available) │
│   [Confirm Sent] → Audit logged      │
│                                      │
│ Status: ✓ Completed                  │
│ Logged: 2026-05-07 11:15             │
│ Who: Admin (carlos@unrc.edu.ar)      │
│                                      │
└──────────────────────────────────────┘
```

---

## 8. CLI COMMANDS (Artisan)

```bash
# Manual sync
php artisan lucy:sync-sial --date=2026-05-07 --type=alumno_real

# Check lifecycle (dry-run)
php artisan lucy:lifecycle-check --dry-run

# Retry failed jobs
php artisan lucy:retry-failed --platform=teams

# Queue status
php artisan lucy:queue-status

# Test SIAL connection
php artisan lucy:test-sial-connection

# Export audit log
php artisan lucy:audit-export --from=2026-01-01 --to=2026-05-07 --output=audit.csv

# Suspend student (manual)
php artisan lucy:suspend-student a[12345678]

# Password reset (trigger email flow)
php artisan lucy:password-reset a[12345678] --send-to=personal
```

---

## 9. PROJECT STRUCTURE (Laravel)

```
lucy/
├── app/
│   ├── Console/Commands/
│   │   ├── SyncSialCommand.php
│   │   ├── LifecycleCheckCommand.php
│   │   ├── RetryFailedCommand.php
│   │   └── PasswordResetCommand.php
│   ├── Jobs/
│   │   ├── SialSyncJob.php
│   │   ├── ProcessStudentJob.php
│   │   ├── Teams/
│   │   ├── Moodle/
│   │   ├── Email/
│   │   └── Lifecycle/
│   ├── Services/
│   │   ├── SialApiService.php
│   │   ├── TeamsService.php
│   │   ├── MoodleService.php
│   │   ├── EmailService.php
│   │   └── StudentLifecycleService.php
│   ├── Models/
│   │   ├── Student.php
│   │   ├── StudentAccount.php
│   │   ├── AuditLog.php
│   │   └── CronConfig.php
│   ├── Http/
│   │   ├── Controllers/
│   │   │   ├── DashboardController.php
│   │   │   ├── ConfigController.php
│   │   │   ├── StudentController.php
│   │   │   └── AuditController.php
│   │   └── Requests/ (validation)
│   └── Exceptions/
│       ├── SialApiException.php
│       ├── TeamsException.php
│       └── JobFailedException.php
├── database/
│   ├── migrations/
│   └── seeders/
├── routes/
│   ├── api.php (API for Vue frontend)
│   └── web.php
├── resources/
│   └── js/ (Vue components)
│       ├── pages/
│       │   ├── Dashboard.vue
│       │   ├── Configuration.vue
│       │   ├── Students.vue
│       │   └── Audit.vue
│       ├── components/
│       └── App.vue
├── tests/
│   ├── Unit/
│   │   ├── Services/
│   │   └── Models/
│   ├── Integration/
│   │   ├── SialSyncTest.php
│   │   └── JobQueueTest.php
│   └── Feature/
│       ├── DashboardTest.php
│       └── PasswordResetTest.php
├── config/
│   ├── lucy.php (Lucy-specific config)
│   └── queue.php
└── .env
```

---

## 10. IMPLEMENTATION PLAN (Sprints)

### Sprint 1: Core Data Model + CLI (Week 1-2)
- [ ] Database migrations
- [ ] Student model + relationships
- [ ] SialSyncJob (query API, parse response)
- [ ] ProcessStudentJob (validation, routing)
- [ ] Audit logging infrastructure
- [ ] Tests: unit (models), integration (SIAL connector)

### Sprint 2: Queues (Week 3-4)
- [ ] Teams queue jobs (create, suspend)
- [ ] Moodle queue jobs (enroll, suspend)
- [ ] Email queue job
- [ ] Retry logic + deadletter
- [ ] Tests: job execution, retry behavior

### Sprint 3: Admin API + Configuration (Week 5-6)
- [ ] Configuration CRUD (cron_config table)
- [ ] API endpoints for dashboard
- [ ] Real-time queue status endpoint
- [ ] Password reset flow (email verification)
- [ ] Tests: API endpoints, configuration validation

### Sprint 4: Frontend (Vue.js) (Week 7-8)
- [ ] Dashboard layout
- [ ] Configuration form (editable crons)
- [ ] Real-time queue status (WebSocket or polling)
- [ ] Audit log viewer
- [ ] Student search + actions
- [ ] Tests: component rendering, API integration

### Sprint 5: Lifecycle Management (Week 9)
- [ ] Lifecycle check job (inactivity detection)
- [ ] Suspension workflow
- [ ] Tests: lifecycle logic, edge cases

### Sprint 6: Testing + Hardening (Week 10-11)
- [ ] End-to-end tests (full flow: SIAL → Teams → Moodle → audit)
- [ ] Error scenarios (API timeouts, bad data)
- [ ] Performance (1300 students in X seconds)
- [ ] Documentation

### Sprint 7: Deployment + Monitoring (Week 12)
- [ ] Deploy to DonWeb VPS
- [ ] Set up logging (Sentry, file logs)
- [ ] Health check endpoints
- [ ] Maintenance runbook

---

## 11. SUCCESS CRITERIA

✅ Lucy processes 1300 students without error  
✅ Failed jobs are visible in dashboard + auto-retry works  
✅ Audit log captures every action (who, when, what, why)  
✅ Admin can configure crons from UI (no code changes needed)  
✅ Password reset flow is clear (email verification + audit)  
✅ 1yr+ inactive students are auto-suspended (soft delete)  
✅ Code is readable, testable, maintainable by one person  

---

## 12. TECH DECISIONS

| Component | Choice | Why |
|-----------|--------|-----|
| Backend | Laravel 11 | PHP ecosystem, Artisan CLI, queue support (Horizon), ORM |
| Frontend | Vue 3 + Inertia | Server-side rendering compatible, real-time updates easy |
| Queue | Redis + Laravel Jobs | Built-in, scales horizontally, retry logic included |
| Database | PostgreSQL | Already using, JSON support, ENUM types |
| Auth | Laravel Sanctum | API-based, admin login simple |
| Testing | Pest + PHPUnit | Modern, concise syntax, built-in |
| Deployment | Docker (same as Lucy 0.1) or bare metal | VPS already set up, minimal changes |

---

## 13. NEXT ACTIONS

1. [ ] Review this spec with backend + frontend devs
2. [ ] Validate SIAL API endpoints (documentation)
3. [ ] Confirm Teams API auth method (app registration, scopes)
4. [ ] Confirm Moodle API capabilities (user creation, enrollment)
5. [ ] Set up local dev environment (Docker or native PHP 8.3)
6. [ ] Sprint 1 kickoff

---

**Created:** May 2026  
**Last Updated:** This document  
**Next Review:** After Sprint 1
