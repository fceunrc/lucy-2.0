# By Carlos Dagorret (c) - 2026
from __future__ import annotations

import csv
from pathlib import Path

import pytest
from click.testing import CliRunner

from apps.audit.models import AuditLog
from apps.persons.models import Person
from apps.user_accounts.models import UserAccount
from src.cli.main import cli
from src.domain.enums import (
    AuditActionType,
    AuditStatus,
    PersonType,
    ServiceType,
)


@pytest.mark.unit
@pytest.mark.django_db(transaction=True)
class TestCliCommands:
    def test_person_create_valid(self):
        runner = CliRunner()
        result = runner.invoke(
            cli,
            [
                "person",
                "create",
                "--dni",
                "50123123",
                "--nombre",
                "Persona Uno",
                "--email",
                "persona1@example.com",
                "--type",
                "student",
            ],
        )
        assert result.exit_code == 0
        assert Person.objects.filter(dni="50123123").exists()

    def test_person_create_dni_duplicado(self, test_person):
        runner = CliRunner()
        result = runner.invoke(
            cli,
            [
                "person",
                "create",
                "--dni",
                test_person.dni,
                "--nombre",
                "Duplicado",
                "--email",
                "dup@example.com",
                "--type",
                "student",
            ],
        )
        assert result.exit_code != 0
        assert "DNI ya existe" in result.output

    def test_person_create_invalid_email(self):
        runner = CliRunner()
        result = runner.invoke(
            cli,
            [
                "person",
                "create",
                "--dni",
                "60123123",
                "--nombre",
                "Persona Dos",
                "--email",
                "invalido",
                "--type",
                "student",
            ],
        )
        assert result.exit_code != 0

    def test_person_create_invalid_dni(self):
        runner = CliRunner()
        result = runner.invoke(
            cli,
            [
                "person",
                "create",
                "--dni",
                "123",
                "--nombre",
                "Persona Tres",
                "--email",
                "p3@example.com",
                "--type",
                "student",
            ],
        )
        assert result.exit_code != 0

    def test_person_list(self, test_person):
        runner = CliRunner()
        result = runner.invoke(cli, ["person", "list"])
        assert result.exit_code == 0
        assert test_person.dni in result.output

    def test_person_show(self, test_person):
        runner = CliRunner()
        result = runner.invoke(cli, ["person", "show", "--person-id", str(test_person.id)])
        assert result.exit_code == 0
        assert test_person.dni in result.output

    def test_accounts_list(self, test_person):
        UserAccount.objects.create(
            person=test_person,
            service=ServiceType.TEAMS.value,
            account_id="a99999999@eco.unrc.edu.ar",
            status="active",
        )
        runner = CliRunner()
        result = runner.invoke(cli, ["accounts", "list"])
        assert result.exit_code == 0
        assert "teams" in result.output

    def test_actions_create_user_teams(self, test_person, system_config_teams):
        runner = CliRunner()
        result = runner.invoke(
            cli,
            ["actions", "create_user_teams", "--person-id", str(test_person.id)],
        )
        assert result.exit_code == 0
        assert UserAccount.objects.filter(
            person=test_person, service=ServiceType.TEAMS.value
        ).exists()

    def test_actions_create_user_teams_person_no_existe(self, system_config_teams):
        runner = CliRunner()
        result = runner.invoke(
            cli,
            [
                "actions",
                "create_user_teams",
                "--person-id",
                "00000000-0000-0000-0000-000000000000",
            ],
        )
        assert result.exit_code != 0
        assert "Person no existe" in result.output

    def test_actions_create_user_moodle(self, test_person, system_config_moodle):
        runner = CliRunner()
        result = runner.invoke(
            cli,
            ["actions", "create_user_moodle", "--person-id", str(test_person.id)],
        )
        assert result.exit_code == 0
        assert UserAccount.objects.filter(
            person=test_person, service=ServiceType.MOODLE.value
        ).exists()

    def test_health_status(self, monkeypatch):
        runner = CliRunner()
        monkeypatch.setattr("src.cli.commands.health._check_postgresql", lambda: "Connected")
        monkeypatch.setattr("src.cli.commands.health._check_redis", lambda: "Ping successful")
        monkeypatch.setattr("src.cli.commands.health._check_celery", lambda: "App loaded")
        result = runner.invoke(cli, ["health", "status"])
        assert result.exit_code == 0
        assert "PostgreSQL" in result.output

    def test_batch_provision_csv(self, tmp_path, system_config_teams, system_config_moodle):
        csv_path = _make_csv(tmp_path, rows=[["70123123", "Uno", "uno@example.com", "student"]])
        runner = CliRunner()
        result = runner.invoke(cli, ["batch", "provision_csv", "--file", str(csv_path)])
        assert result.exit_code == 0
        assert Person.objects.filter(dni="70123123").exists()
        assert UserAccount.objects.filter(person__dni="70123123").count() == 2

    def test_batch_provision_csv_skip_teams(self, tmp_path, system_config_teams, system_config_moodle):
        csv_path = _make_csv(tmp_path, rows=[["71123123", "Dos", "dos@example.com", "student"]])
        runner = CliRunner()
        result = runner.invoke(
            cli,
            ["batch", "provision_csv", "--file", str(csv_path), "--skip-teams"],
        )
        assert result.exit_code == 0
        assert UserAccount.objects.filter(person__dni="71123123", service="teams").count() == 0

    def test_batch_provision_csv_skip_moodle(self, tmp_path, system_config_teams, system_config_moodle):
        csv_path = _make_csv(tmp_path, rows=[["72123123", "Tres", "tres@example.com", "student"]])
        runner = CliRunner()
        result = runner.invoke(
            cli,
            ["batch", "provision_csv", "--file", str(csv_path), "--skip-moodle"],
        )
        assert result.exit_code == 0
        assert UserAccount.objects.filter(person__dni="72123123", service="moodle").count() == 0

    def test_batch_provision_csv_continue_on_error(self, tmp_path, system_config_teams, system_config_moodle):
        csv_path = _make_csv(
            tmp_path,
            rows=[
                ["73123123", "Valido", "valido@example.com", "student"],
                ["bad", "Invalido", "invalido", "student"],
                ["74123123", "Valido2", "valido2@example.com", "student"],
            ],
        )
        runner = CliRunner()
        result = runner.invoke(
            cli,
            ["batch", "provision_csv", "--file", str(csv_path), "--continue-on-error"],
        )
        assert result.exit_code == 0
        assert Person.objects.filter(dni="73123123").exists()
        assert Person.objects.filter(dni="74123123").exists()
        assert "Errors: 1" in result.output


def _make_csv(tmp_path: Path, rows: list[list[str]]) -> Path:
    path = tmp_path / "input.csv"
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["dni", "nombre", "email", "type"])
        for row in rows:
            writer.writerow(row)
    return path
