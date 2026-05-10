# By Carlos Dagorret (c) - 2026
"""
File: src/cli/commands/actions.py
Description: CLI para crear cuentas Teams y Moodle.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

from __future__ import annotations

import os
from collections.abc import Callable
from typing import TYPE_CHECKING, Any, NoReturn

import click

from src.domain.enums import ServiceType, UserAccountStatus
from src.domain.exceptions import DomainError
from src.domain.person import Person as DomainPerson
from src.domain.user_account import UserAccount as DomainUserAccount

if TYPE_CHECKING:
    from apps.user_accounts.models import UserAccount


class CliError(Exception):
    """Error message intended to be shown directly in the CLI."""


@click.group(name="actions")
def actions_group() -> None:
    """Run action-oriented commands."""


@actions_group.command(name="create_user_teams")
@click.option("--person-id", required=True, help="UUID de la persona.")
def create_user_teams(person_id: str) -> None:
    """Create and persist a Microsoft Teams user account for a person."""
    try:
        account = _create_user_account(person_id, ServiceType.TEAMS)
    except (CliError, DomainError) as exc:
        _abort(str(exc))
    except Exception as exc:
        _abort(f"Service falla: {exc}")

    click.secho(
        f"\u2713 Teams account created: {account.account_id}",
        fg="green",
    )


@actions_group.command(name="create_user_moodle")
@click.option("--person-id", required=True, help="UUID de la persona.")
def create_user_moodle(person_id: str) -> None:
    """Create and persist a Moodle user account for a person."""
    try:
        account = _create_user_account(person_id, ServiceType.MOODLE)
    except (CliError, DomainError) as exc:
        _abort(str(exc))
    except Exception as exc:
        _abort(f"Service falla: {exc}")

    click.secho(
        f"\u2713 Moodle account created: {account.account_id}",
        fg="green",
    )


def _ensure_django() -> None:
    """Initialize Django if this command module is used outside main.py."""
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

    import django
    from django.apps import apps

    if not apps.ready:
        django.setup()


def _create_user_account(
    person_id: str,
    service_type: ServiceType,
) -> "UserAccount":
    """Provision a service account and persist it with the Django ORM."""
    _ensure_django()

    from django.conf import settings
    from django.core.exceptions import ValidationError as DjangoValidationError
    from django.db import IntegrityError, transaction

    from apps.persons.models import Person
    from apps.dashboard.models import SystemConfig
    from apps.user_accounts.models import UserAccount
    from src.services.moodle import MoodleService
    from src.services.teams import TeamsService

    try:
        person = Person.objects.get(id=person_id)
    except (Person.DoesNotExist, ValueError, DjangoValidationError) as exc:
        raise CliError(f"Person no existe: {person_id}") from exc

    if service_type is ServiceType.TEAMS:
        try:
            system_config = SystemConfig.objects.get(
                service=SystemConfig.SERVICE_TEAMS
            )
        except SystemConfig.DoesNotExist as exc:
            raise CliError("Falta SystemConfig para service=teams") from exc
        service = TeamsService(
            graph_api_url=settings.TEAMS_GRAPH_API_URL,
            token=settings.TEAMS_TOKEN,
            config=system_config,
        )
    elif service_type is ServiceType.MOODLE:
        try:
            system_config = SystemConfig.objects.get(
                service=SystemConfig.SERVICE_MOODLE
            )
        except SystemConfig.DoesNotExist as exc:
            raise CliError("Falta SystemConfig para service=moodle") from exc
        service = MoodleService(
            moodle_url=settings.MOODLE_URL,
            token=settings.MOODLE_TOKEN,
            config=system_config,
        )
    else:
        raise CliError(f"Servicio no soportado: {service_type.value}")

    domain_account = _call_create_account(service, person.to_domain())
    domain_account.validate()

    try:
        with transaction.atomic():
            account, _created = UserAccount.objects.update_or_create(
                person=person,
                service=service_type.value,
                defaults={
                    "account_id": domain_account.account_id,
                    "status": UserAccountStatus.ACTIVE.value,
                },
            )
    except IntegrityError as exc:
        raise CliError(
            "Ya existe una cuenta "
            f"{service_type.value} para person-id {person_id}"
        ) from exc

    return account


def _call_create_account(
    service: Any,
    person: DomainPerson,
) -> DomainUserAccount:
    """Call the service account creation API exposed by the current service."""
    method = getattr(service, "create_account", None)
    if method is None:
        method = getattr(service, "create_user", None)
    if method is None:
        raise CliError(
            "El servicio no implementa create_account ni create_user"
        )

    create: Callable[[DomainPerson], DomainUserAccount] = method
    return create(person)


def _abort(message: str) -> NoReturn:
    """Print a red CLI error and terminate with a non-zero status."""
    click.echo(click.style(f"Error: {message}", fg="red"), err=True)
    raise click.exceptions.Exit(1)
