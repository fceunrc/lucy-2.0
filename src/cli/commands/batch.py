# By Carlos Dagorret (c) - 2026
"""
File: src/cli/commands/batch.py
Description: CLI para procesar CSV de aspirantes.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

from __future__ import annotations

import csv
import os
from pathlib import Path
from typing import NoReturn

import click

from src.cli.commands.actions import _create_user_account
from src.cli.commands.person import CliError, _create_person
from src.domain.enums import PersonType, ServiceType
from src.domain.exceptions import DomainError

REQUIRED_COLUMNS = {"dni", "nombre", "email", "type"}


@click.group(name="batch")
def batch_group() -> None:
    """Run batch provisioning commands."""


@batch_group.command(name="provision_csv")
@click.option(
    "--file",
    "csv_file",
    required=True,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help="CSV con columnas dni,nombre,email,type.",
)
@click.option(
    "--teams/--skip-teams",
    default=True,
    show_default=True,
    help="Crear cuentas Teams.",
)
@click.option(
    "--moodle/--skip-moodle",
    default=True,
    show_default=True,
    help="Crear cuentas Moodle.",
)
@click.option(
    "--continue-on-error/--stop-on-error",
    default=True,
    show_default=True,
    help="Continuar procesando filas con error.",
)
def provision_csv(
    csv_file: Path,
    teams: bool,
    moodle: bool,
    continue_on_error: bool,
) -> None:
    """Provision people and accounts from a CSV file."""
    try:
        summary = _provision_csv(
            csv_file=csv_file,
            create_teams=teams,
            create_moodle=moodle,
            continue_on_error=continue_on_error,
        )
    except Exception as exc:
        _abort(str(exc))

    click.echo(
        "Processed: {processed} | Created people: {created_people} | "
        "Accounts: {accounts} | Errors: {errors}".format(**summary)
    )


def _ensure_django() -> None:
    """Initialize Django if this command module is used outside main.py."""
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

    import django
    from django.apps import apps

    if not apps.ready:
        django.setup()


def _provision_csv(
    csv_file: Path,
    create_teams: bool = True,
    create_moodle: bool = True,
    continue_on_error: bool = True,
) -> dict[str, int]:
    """Provision people and selected accounts from a CSV file."""
    _ensure_django()

    summary = {
        "processed": 0,
        "created_people": 0,
        "accounts": 0,
        "errors": 0,
    }

    with csv_file.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        _validate_headers(reader.fieldnames)
        for row_number, row in enumerate(reader, start=2):
            summary["processed"] += 1
            try:
                person, created = _get_or_create_person(row)
                summary["created_people"] += int(created)
                summary["accounts"] += _create_selected_accounts(
                    person_id=str(person.id),
                    create_teams=create_teams,
                    create_moodle=create_moodle,
                )
                click.echo(f"✓ Row {row_number}: {person.dni}")
            except Exception as exc:
                summary["errors"] += 1
                click.echo(
                    click.style(f"Error row {row_number}: {exc}", fg="red"),
                    err=True,
                )
                if not continue_on_error:
                    raise

    return summary


def _validate_headers(headers: list[str] | None) -> None:
    """Validate that the CSV contains all required columns."""
    if headers is None:
        raise CliError("CSV vacío o sin headers")
    missing = REQUIRED_COLUMNS.difference(headers)
    if missing:
        raise CliError(
            "CSV sin columnas requeridas: " + ", ".join(sorted(missing))
        )


def _get_or_create_person(row: dict[str, str]) -> tuple[object, bool]:
    """Return an existing person by DNI or create it from CSV row data."""
    from apps.persons.models import Person

    dni = row["dni"].strip()
    try:
        person = _create_person(
            dni=dni,
            nombre=row["nombre"].strip(),
            email=row["email"].strip(),
            person_type=PersonType(row["type"].strip()),
        )
    except CliError as exc:
        if "DNI ya existe" not in str(exc):
            raise
        return Person.objects.get(dni=dni), False
    except DomainError:
        raise
    return person, True


def _create_selected_accounts(
    person_id: str,
    create_teams: bool,
    create_moodle: bool,
) -> int:
    """Create selected service accounts for one person."""
    created = 0
    if create_teams:
        _create_user_account(person_id, ServiceType.TEAMS)
        created += 1
    if create_moodle:
        _create_user_account(person_id, ServiceType.MOODLE)
        created += 1
    return created


def _abort(message: str) -> NoReturn:
    """Print a red CLI error and terminate with a non-zero status."""
    click.echo(click.style(f"Error: {message}", fg="red"), err=True)
    raise click.exceptions.Exit(1)
