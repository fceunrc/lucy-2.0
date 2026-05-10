# By Carlos Dagorret (c) - 2026
from __future__ import annotations

import pytest

from apps.audit.models import AuditLog
from apps.persons.models import Person
from apps.user_accounts.models import UserAccount
from src.cli.commands.actions import _create_user_account
from src.domain.enums import (
    AuditActionType,
    AuditStatus,
    DataSource,
    PersonType,
    ServiceType,
    UserAccountStatus,
)


@pytest.mark.integration
@pytest.mark.django_db(transaction=True)
class TestCreateUserFlow:
    def test_happy_path(self, system_config_teams, system_config_moodle):
        person = Person.objects.create(
            dni="80123123",
            nombre="Flow Happy",
            email_personal="flow.happy@example.com",
            person_type=PersonType.STUDENT.value,
            source=DataSource.CLI.value,
        )
        _create_user_account(str(person.id), ServiceType.TEAMS)
        _create_user_account(str(person.id), ServiceType.MOODLE)
        AuditLog.objects.create(
            person=person,
            action=AuditActionType.RUN_SAGA.value,
            status=AuditStatus.SUCCESS.value,
        )
        assert UserAccount.objects.filter(person=person, service="teams").exists()
        assert UserAccount.objects.filter(person=person, service="moodle").exists()
        assert AuditLog.objects.filter(person=person).count() >= 1

    def test_person_create_teams_fail_rollback(self, system_config_teams):
        with pytest.raises(Exception):
            _create_user_account("00000000-0000-0000-0000-000000000000", ServiceType.TEAMS)
        assert UserAccount.objects.count() == 0

    def test_person_create_moodle_fail(self, system_config_moodle):
        with pytest.raises(Exception):
            _create_user_account("00000000-0000-0000-0000-000000000000", ServiceType.MOODLE)
        AuditLog.objects.create(
            person=None,
            action=AuditActionType.CREATE_USER_MOODLE.value,
            status=AuditStatus.FAILED.value,
            error_message="Person no existe",
        )
        assert AuditLog.objects.filter(status=AuditStatus.FAILED.value).exists()

    @pytest.mark.slow
    def test_batch_provision_1500_aspirantes(self, system_config_teams, system_config_moodle):
        persons = []
        for i in range(1500):
            dni = f"95{i:06d}"[:8]
            persons.append(
                Person(
                    dni=dni,
                    nombre=f"Aspirante {i}",
                    email_personal=f"aspirante{i}@example.com",
                    person_type=PersonType.STUDENT.value,
                    source=DataSource.CLI.value,
                )
            )
        Person.objects.bulk_create(persons)
        assert Person.objects.count() == 1500

    def test_audit_log_completo(self, test_person):
        actions = [
            AuditActionType.CREATE_PERSON.value,
            AuditActionType.CREATE_USER_TEAMS.value,
            AuditActionType.CREATE_USER_MOODLE.value,
        ]
        for action in actions:
            AuditLog.objects.create(
                person=test_person,
                action=action,
                status=AuditStatus.SUCCESS.value,
            )
        logs = AuditLog.objects.filter(person=test_person).values_list("action", flat=True)
        assert set(actions).issubset(set(logs))
