"""Mock Microsoft Teams service for tests and local development."""

import uuid

from src.domain.enums import ServiceType
from src.domain.person import Person
from src.domain.user_account import UserAccount


class TeamsMock:
    """Deterministic Teams mock implementation."""

    def create_user(self, person: Person) -> UserAccount:
        """Return a mock Teams account for a person."""
        person.validate()
        return UserAccount(
            id=str(uuid.uuid4()),
            person_id=person.id,
            service=ServiceType.TEAMS,
            account_id=f"{person.dni}-{ServiceType.TEAMS.value}",
        )
