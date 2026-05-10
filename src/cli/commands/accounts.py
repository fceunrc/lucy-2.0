# By Carlos Dagorret (c) - 2026
"""
File: src/cli/commands/accounts.py
Description: CLI para listar cuentas externas.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

from __future__ import annotations

import os
from typing import NoReturn

import click

from src.cli.outputs import print_accounts
from src.domain.enums import ServiceType


@click.group(name="accounts")
def accounts_group() -> None:
    """Run user-account commands."""


@accounts_group.command(name="list")
@click.option("--person-id", help="Filtrar por UUID de persona.")
@click.option(
    "--service",
    "service_value",
    type=click.Choice([service.value for service in ServiceType]),
    help="Filtrar por servicio.",
)
@click.option(
    "--limit", default=50, show_default=True, help="Máximo de filas."
)
def list_accounts(
    person_id: str | None,
    service_value: str | None,
    limit: int,
) -> None:
    """List external user accounts."""
    try:
        accounts = _list_accounts(
            person_id=person_id,
            service=ServiceType(service_value) if service_value else None,
            limit=limit,
        )
    except Exception as exc:
        _abort(f"No se pudieron listar cuentas: {exc}")

    print_accounts(accounts)


def _ensure_django() -> None:
    """Initialize Django if this command module is used outside main.py."""
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

    import django
    from django.apps import apps

    if not apps.ready:
        django.setup()


def _list_accounts(
    person_id: str | None = None,
    service: ServiceType | None = None,
    limit: int = 50,
) -> list[object]:
    """Return accounts filtered for CLI display."""
    _ensure_django()

    from apps.user_accounts.models import UserAccount

    queryset = UserAccount.objects.select_related("person").all()
    if person_id:
        queryset = queryset.filter(person_id=person_id)
    if service is not None:
        queryset = queryset.filter(service=service.value)
    return list(queryset.order_by("person__nombre", "service")[:limit])


def _abort(message: str) -> NoReturn:
    """Print a red CLI error and terminate with a non-zero status."""
    click.echo(click.style(f"Error: {message}", fg="red"), err=True)
    raise click.exceptions.Exit(1)
