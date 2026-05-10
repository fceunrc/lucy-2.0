# By Carlos Dagorret (c) - 2026
"""
File: apps/tasks/actions.py
Description: Celery tasks para provisioning externo.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

from typing import Protocol

from celery import shared_task
from django.conf import settings

from apps.dashboard.models import SystemConfig
from apps.persons.models import Person
from apps.user_accounts.models import UserAccount
from src.domain.enums import ServiceType, UserAccountStatus
from src.domain.person import Person as DomainPerson
from src.domain.user_account import UserAccount as DomainUserAccount
from src.services.evelia import EveliaService
from src.services.moodle import MoodleService
from src.services.teams import TeamsService


class ProvisioningService(Protocol):
    """Protocol implemented by external account provisioning services."""

    def create_user(self, person: DomainPerson) -> DomainUserAccount:
        """Create a user account for a person."""


def _persist_account(
    person_id: str,
    service_type: ServiceType,
    service: ProvisioningService,
) -> dict[str, str]:
    """Provision and persist an external user account."""
    person = Person.objects.get(id=person_id)
    domain_account = service.create_user(person.to_domain())
    account, _created = UserAccount.objects.update_or_create(
        person=person,
        service=service_type.value,
        defaults={
            "account_id": domain_account.account_id,
            "status": UserAccountStatus.ACTIVE.value,
        },
    )
    return {
        "id": str(account.id),
        "person_id": str(person.id),
        "service": service_type.value,
        "account_id": account.account_id,
        "status": account.status,
    }


@shared_task(name="apps.tasks.actions.create_user_teams")
def create_user_teams(person_id: str) -> dict[str, str]:
    """Create and persist a Microsoft Teams account for a person."""
    config = SystemConfig.objects.get(service=SystemConfig.SERVICE_TEAMS)
    service = TeamsService(
        graph_api_url=settings.TEAMS_GRAPH_API_URL,
        token=settings.TEAMS_TOKEN,
        config=config,
    )
    return _persist_account(person_id, ServiceType.TEAMS, service)


@shared_task(name="apps.tasks.actions.create_user_moodle")
def create_user_moodle(person_id: str) -> dict[str, str]:
    """Create and persist a Moodle account for a person."""
    config = SystemConfig.objects.get(service=SystemConfig.SERVICE_MOODLE)
    service = MoodleService(
        moodle_url=settings.MOODLE_URL,
        token=settings.MOODLE_TOKEN,
        config=config,
    )
    return _persist_account(person_id, ServiceType.MOODLE, service)


@shared_task(name="apps.tasks.actions.create_user_evelia")
def create_user_evelia(person_id: str) -> dict[str, str]:
    """Create and persist an Evelia account for a person."""
    service = EveliaService()
    return _persist_account(person_id, ServiceType.EVELIA, service)
