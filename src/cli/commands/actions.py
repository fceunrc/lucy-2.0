"""CLI commands for account provisioning actions."""

import click

from src.domain.enums import ServiceType, validate_service


@click.group(name="actions")
def actions_group() -> None:
    """Run action-oriented commands."""


@actions_group.command(name="create-user")
@click.argument("service", type=click.Choice([service.value for service in ServiceType]))
@click.argument("person-id")
def create_user(service: str, person_id: str) -> None:
    """Print the selected user-creation action."""
    service_type = validate_service(service)
    click.echo(f"{service_type.value}:{person_id}")
