"""Evelia user-account creation use case."""

from src.domain.person import Person
from src.domain.user_account import UserAccount
from src.services.evelia import EveliaService


class CreateUserEvelia:
    """Create an Evelia account for a person."""

    def __init__(self, evelia_service: EveliaService) -> None:
        """Initialize the use case with an Evelia service."""
        self.evelia_service = evelia_service

    def execute(self, person: Person) -> UserAccount:
        """Create the Evelia user account."""
        person.validate()
        return self.evelia_service.create_user(person)
