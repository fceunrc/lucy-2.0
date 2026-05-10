# By Carlos Dagorret (c) - 2026
"""Dashboard fixture generator — 100 deterministic persons + accounts + audit logs."""

from datetime import timedelta

from django.db import connection, transaction
from django.utils import timezone

from apps.audit.models import AuditLog
from apps.persons.models import Person
from apps.user_accounts.models import UserAccount
from src.domain.enums import (
    AuditActionType,
    AuditStatus,
    DataSource,
    PersonStatus,
    PersonType,
    ServiceType,
    UserAccountStatus,
)

_FIRST_NAMES = [
    "Juan", "María", "Carlos", "Ana", "Luis", "Laura", "Pedro", "Sofía",
    "Roberto", "Elena", "Diego", "Carmen", "Miguel", "Lucía", "Pablo", "Isabel",
]
_LAST_NAMES = [
    "García", "López", "Martínez", "González", "Rodríguez", "Fernández",
    "Hernández", "Pérez", "Sánchez", "Romero", "Torres", "Díaz",
]

FIXTURE_DNI_RANGE = range(1, 101)  # 70000001 – 70000100


def _dni(i: int) -> str:
    return f"7000{i:04d}"


def _params(i: int) -> dict:
    """Return type/status/source for the i-th fixture person (1-indexed)."""
    person_type = (
        PersonType.STUDENT       if i <= 60 else
        PersonType.POSTGRADUATE  if i <= 85 else
        PersonType.CIVILIAN
    )
    status = PersonStatus.ACTIVE if i <= 95 else PersonStatus.SUSPENDED
    source = (
        DataSource.SIAL if i <= 70 else
        DataSource.CLI  if i <= 90 else
        DataSource.FORM
    )
    return {"person_type": person_type, "status": status, "source": source}


@transaction.atomic
def generate_dashboard_fixtures() -> dict[str, int]:
    """
    Create 100 deterministic persons + 160 accounts + 280 audit logs.
    Idempotent: removes any existing rows with DNIs 70000001-70000100 first.
    """
    dni_list = [_dni(i) for i in FIXTURE_DNI_RANGE]

    # ── clean slate ────────────────────────────────────────────────────────────
    AuditLog.objects.filter(person__dni__in=dni_list).delete()
    Person.objects.filter(dni__in=dni_list).delete()

    persons_created = accounts_created = 0
    audit_rows: list[AuditLog] = []

    # ── persons ────────────────────────────────────────────────────────────────
    for i in FIXTURE_DNI_RANGE:
        nombre   = _FIRST_NAMES[(i - 1) % len(_FIRST_NAMES)]
        apellido = _LAST_NAMES [(i - 1) % len(_LAST_NAMES)]
        dni      = _dni(i)

        person = Person.objects.create(
            dni=dni,
            nombre=f"{nombre} {apellido}",
            email_personal=f"{nombre.lower()}.{apellido.lower()}{dni[-4:]}@ejemplo.edu.ar",
            **_params(i),
        )
        persons_created += 1
        audit_rows.append(AuditLog(
            person=person,
            action=AuditActionType.CREATE_PERSON,
            status=AuditStatus.SUCCESS,
        ))

        # ── accounts (first 80 persons) ────────────────────────────────────────
        if i <= 80:
            UserAccount.objects.create(
                person=person,
                service=ServiceType.TEAMS,
                account_id=f"{dni}-teams",
                status=UserAccountStatus.ACTIVE,
            )
            UserAccount.objects.create(
                person=person,
                service=ServiceType.MOODLE,
                account_id=f"{dni}-moodle",
                status=UserAccountStatus.ACTIVE,
            )
            accounts_created += 2

            audit_rows.append(AuditLog(
                person=person,
                action=AuditActionType.CREATE_USER_TEAMS,
                status=AuditStatus.SUCCESS,
            ))
            audit_rows.append(AuditLog(
                person=person,
                action=AuditActionType.CREATE_USER_MOODLE,
                status=AuditStatus.SUCCESS,
            ))

    # ── 20 extra run_saga entries (persons 1-20) ───────────────────────────────
    for person in Person.objects.filter(dni__in=[_dni(i) for i in range(1, 21)]):
        audit_rows.append(AuditLog(
            person=person,
            action=AuditActionType.RUN_SAGA,
            status=AuditStatus.SUCCESS,
        ))

    logs = AuditLog.objects.bulk_create(audit_rows)
    audit_created = len(logs)

    # ── spread timestamps over the last 30 days via raw SQL ────────────────────
    base = timezone.now() - timedelta(days=30)
    with connection.cursor() as cur:
        for j, log in enumerate(logs):
            ts = base + timedelta(minutes=j * 5)
            cur.execute(
                "UPDATE audit_auditlog SET created_at = %s WHERE id = %s",
                [ts, str(log.id)],
            )

    return {
        "persons":    persons_created,
        "accounts":   accounts_created,
        "audit_logs": audit_created,
    }
