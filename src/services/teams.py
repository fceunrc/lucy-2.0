# By Carlos Dagorret (c) - 2026
"""
File: src/services/teams.py
Description: TeamsService para cuentas Microsoft Teams.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

import uuid
from typing import Protocol

from src.domain.enums import ServiceType
from src.domain.person import Person
from src.domain.user_account import UserAccount
from src.services.base import BaseService


class AccountIdConfig(Protocol):
    """Protocol for account-id generation configuration."""

    def generate_account_id(self, person: Person) -> str:
        """Generate account_id for a person."""


class TeamsService(BaseService):
    """Service facade for Microsoft Teams account provisioning."""

    def __init__(
        self,
        graph_api_url: str,
        token: str,
        config: AccountIdConfig,
        request_timeout: int = 5,
    ) -> None:
        """Initialize the Teams service client."""
        super().__init__(
            name=ServiceType.TEAMS.value,
            request_timeout=request_timeout,
        )
        self.graph_api_url = self.require_url(
            "TEAMS_GRAPH_API_URL",
            graph_api_url,
        )
        self.token = self.require_config("TEAMS_TOKEN", token)
        self.config = config

    def create_account(self, person: Person) -> UserAccount:
        """Create a Microsoft Teams account for a person."""
        return self.create_user(person)

    def create_user(self, person: Person) -> UserAccount:
        """Create a Microsoft Teams account for a person."""

        def action() -> UserAccount:
            person.validate()
            return UserAccount(
                id=str(uuid.uuid4()),
                person_id=person.id,
                service=ServiceType.TEAMS,
                account_id=self.config.generate_account_id(person),
            )

        return self.call(action)
