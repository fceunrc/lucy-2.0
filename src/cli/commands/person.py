"""
File: src/cli/commands/person.py
Description: CLI para crear personas desde consola.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

from __future__ import annotations

import os
import uuid
from typing import TYPE_CHECKING, NoReturn

import click

from src.domain.enums import DataSource, PersonType
from src.domain.exceptions import DomainError
from src.domain.person import Person as DomainPerson

if TYPE_CHECKING:
    from apps.persons.models import Person


class CliError(Exception):
    """Error message intended to be shown directly in the CLI."""


@click.group(name="person")
def person_group() -> None:
    """Run person-oriented commands."""


@person_group.command(name="create")
@click.option("--dni", required=True, help="Documento nacional de identidad.")
@click.option("--nombre", required=True, help="Nombre completo de la persona.")
@click.option("--email", required=True, help="Email personal de la persona.")
@click.option(
    "--type",
    "person_type_value",
    required=True,
    type=click.Choice([person_type.value for person_type in PersonType]),
    help="Tipo de persona.",
)
def create_person(
    dni: str,
    nombre: str,
    email: str,
    person_type_value: str,
) -> None:
    """Create a person in the Django database."""
    try:
        person_type = PersonType(person_type_value)
        person = _create_person(
            dni=dni,
            nombre=nombre,
            email=email,
            person_type=person_type,
        )
    except (CliError, DomainError) as exc:
        _abort(str(exc))
    except Exception as exc:
        _abort(f"No se pudo crear la persona: {exc}")

    click.secho(f"\u2713 Person created: {person.id}", fg="green")


def _ensure_django() -> None:
    """Initialize Django if this command module is used outside main.py."""
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

    import django
    from django.apps import apps

    if not apps.ready:
        django.setup()


def _create_person(
    dni: str,
    nombre: str,
    email: str,
    person_type: PersonType,
) -> "Person":
    """Validate and persist a person using the Django ORM."""
    _ensure_django()

    from django.core.exceptions import ValidationError as DjangoValidationError
    from django.db import IntegrityError, transaction

    from apps.persons.models import Person

    domain_person = DomainPerson(
        id=str(uuid.uuid4()),
        dni=dni,
        nombre=nombre,
        email_personal=email,
        person_type=person_type,
        source=DataSource.CLI,
    )
    domain_person.validate()

    if Person.objects.filter(dni=dni).exists():
        raise CliError(f"DNI ya existe: {dni}")

    try:
        with transaction.atomic():
            person = Person(
                dni=dni,
                nombre=nombre,
                email_personal=email,
                person_type=person_type.value,
                source=DataSource.CLI.value,
            )
            person.full_clean()
            person.save()
    except IntegrityError as exc:
        raise CliError(f"DNI ya existe: {dni}") from exc
    except DjangoValidationError as exc:
        raise CliError(_format_django_validation_error(exc)) from exc

    return person


def _format_django_validation_error(exc: Exception) -> str:
    """Return a compact validation message from a Django validation error."""
    message_dict = getattr(exc, "message_dict", None)
    if message_dict:
        parts: list[str] = []
        for field, messages in message_dict.items():
            joined = ", ".join(str(message) for message in messages)
            parts.append(f"{field}: {joined}")
        return "; ".join(parts)

    messages = getattr(exc, "messages", None)
    if messages:
        return "; ".join(str(message) for message in messages)

    return str(exc)


def _abort(message: str) -> NoReturn:
    """Print a red CLI error and terminate with a non-zero status."""
    click.echo(click.style(f"Error: {message}", fg="red"), err=True)
    raise click.exceptions.Exit(1)
