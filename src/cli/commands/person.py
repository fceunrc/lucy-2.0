"""CLI commands for person operations."""

import click

from src.domain.enums import DataSource, PersonType
from src.domain.person import Person


@click.group(name="person")
def person_group() -> None:
    """Run person-oriented commands."""


@person_group.command(name="validate")
@click.argument("dni")
@click.argument("nombre")
@click.argument("email")
@click.option(
    "--person-type",
    type=click.Choice([person_type.value for person_type in PersonType]),
    default=PersonType.STUDENT.value,
)
def validate_person(dni: str, nombre: str, email: str, person_type: str) -> None:
    """Validate a person payload using the pure domain entity."""
    person = Person(
        id=dni,
        dni=dni,
        nombre=nombre,
        email_personal=email,
        person_type=PersonType(person_type),
        source=DataSource.CLI,
    )
    person.validate()
    click.echo(person.person_type.value)
