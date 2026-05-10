# By Carlos Dagorret (c) - 2026
"""
File: src/tests/unit/test_cli.py
Description: Tests unitarios para comandos CLI.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

from __future__ import annotations

import pytest
from click.testing import CliRunner

from apps.persons.models import Person
from apps.user_accounts.models import UserAccount
from src.cli.commands import health
from src.cli.main import cli
from src.domain.enums import DataSource, PersonType, ServiceType


@pytest.mark.django_db
def test_person_create_command_creates_person() -> None:
    """Create a person from the CLI."""
    runner = CliRunner()

    result = runner.invoke(
        cli,
        [
            "person",
            "create",
            "--dni",
            "12345678",
            "--nombre",
            "Juan Garcia",
            "--email",
            "juan@example.com",
            "--type",
            "student",
        ],
    )

    assert result.exit_code == 0
    assert "Person created:" in result.output

    person = Person.objects.get(dni="12345678")
    assert person.nombre == "Juan Garcia"
    assert person.email_personal == "juan@example.com"
    assert person.person_type == PersonType.STUDENT.value
    assert person.source == DataSource.CLI.value


@pytest.mark.django_db
def test_person_create_command_rejects_duplicate_dni() -> None:
    """Return a CLI error when DNI already exists."""
    Person.objects.create(
        dni="22345678",
        nombre="Existing Person",
        email_personal="existing@example.com",
        person_type=PersonType.STUDENT.value,
        source=DataSource.CLI.value,
    )
    runner = CliRunner()

    result = runner.invoke(
        cli,
        [
            "person",
            "create",
            "--dni",
            "22345678",
            "--nombre",
            "Other Person",
            "--email",
            "other@example.com",
            "--type",
            "student",
        ],
    )

    assert result.exit_code == 1
    assert "DNI ya existe: 22345678" in result.output


@pytest.mark.django_db
def test_actions_commands_create_accounts(settings: object) -> None:
    """Create Teams and Moodle accounts from the CLI."""
    settings.TEAMS_GRAPH_API_URL = "https://graph.microsoft.com/v1.0"
    settings.TEAMS_TOKEN = "valid-teams-token"
    settings.MOODLE_URL = "https://moodle.example.edu.ar"
    settings.MOODLE_TOKEN = "valid-moodle-token"
    person = Person.objects.create(
        dni="32345678",
        nombre="Account Person",
        email_personal="account@example.com",
        person_type=PersonType.STUDENT.value,
        source=DataSource.CLI.value,
    )
    runner = CliRunner()

    teams_result = runner.invoke(
        cli,
        ["actions", "create_user_teams", "--person-id", str(person.id)],
    )
    moodle_result = runner.invoke(
        cli,
        ["actions", "create_user_moodle", "--person-id", str(person.id)],
    )

    assert teams_result.exit_code == 0
    assert "Teams account created: 32345678-teams" in teams_result.output
    assert moodle_result.exit_code == 0
    assert "Moodle account created: 32345678-moodle" in moodle_result.output

    assert UserAccount.objects.filter(
        person=person,
        service=ServiceType.TEAMS.value,
        account_id="32345678-teams",
    ).exists()
    assert UserAccount.objects.filter(
        person=person,
        service=ServiceType.MOODLE.value,
        account_id="32345678-moodle",
    ).exists()


def test_health_status_command_prints_table(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Print health status without touching external services."""
    monkeypatch.setattr(health, "_ensure_django", lambda: None)
    monkeypatch.setattr(health, "_check_postgresql", lambda: "Connected")
    monkeypatch.setattr(health, "_check_redis", lambda: "Ping successful")
    monkeypatch.setattr(health, "_check_celery", lambda: "App loaded")
    runner = CliRunner()

    result = runner.invoke(cli, ["health", "status"])

    assert result.exit_code == 0
    assert "PostgreSQL" in result.output
    assert "Redis" in result.output
    assert "Celery" in result.output
    assert "✓ OK" in result.output
