# By Carlos Dagorret (c) - 2026
"""
File: src/use_cases/create_user_evelia.py
Description: Use case para crear usuario en Evelia.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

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
