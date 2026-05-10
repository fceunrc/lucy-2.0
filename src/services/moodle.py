# By Carlos Dagorret (c) - 2026
"""
File: src/services/moodle.py
Description: MoodleService para cuentas Moodle.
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


class MoodleService(BaseService):
    """Service facade for Moodle account provisioning."""

    def __init__(
        self,
        moodle_url: str,
        token: str,
        config: AccountIdConfig,
        request_timeout: int = 5,
    ) -> None:
        """Initialize the Moodle service client."""
        super().__init__(
            name=ServiceType.MOODLE.value,
            request_timeout=request_timeout,
        )
        self.moodle_url = self.require_url("MOODLE_URL", moodle_url)
        self.token = self.require_config("MOODLE_TOKEN", token)
        self.config = config

    def create_account(self, person: Person) -> UserAccount:
        """Create a Moodle account for a person."""
        return self.create_user(person)

    def create_user(self, person: Person) -> UserAccount:
        """Create a Moodle account for a person."""

        def action() -> UserAccount:
            person.validate()
            return UserAccount(
                id=str(uuid.uuid4()),
                person_id=person.id,
                service=ServiceType.MOODLE,
                account_id=self.config.generate_account_id(person),
            )

        return self.call(action)
