# By Carlos Dagorret (c) - 2026
"""
File: src/services/evelia.py
Description: EveliaService para cuentas manuales.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

import uuid

from src.domain.enums import ServiceType
from src.domain.person import Person
from src.domain.user_account import UserAccount
from src.services.base import BaseService


class EveliaService(BaseService):
    """Service facade for Evelia account provisioning."""

    def __init__(self, request_timeout: int = 5) -> None:
        """Initialize the Evelia service client."""
        super().__init__(
            name=ServiceType.EVELIA.value, request_timeout=request_timeout
        )

    def create_user(self, person: Person) -> UserAccount:
        """Create an Evelia account for a person."""

        def action() -> UserAccount:
            person.validate()
            return UserAccount(
                id=str(uuid.uuid4()),
                person_id=person.id,
                service=ServiceType.EVELIA,
                account_id=f"{person.dni}-{ServiceType.EVELIA.value}",
            )

        return self.call(action)
