# By Carlos Dagorret (c) - 2026
"""
File: src/use_cases/create_user_moodle.py
Description: Use case para crear usuario en Moodle.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

from src.domain.person import Person
from src.domain.user_account import UserAccount
from src.services.moodle import MoodleService


class CreateUserMoodle:
    """Create a Moodle account for a person."""

    def __init__(self, moodle_service: MoodleService) -> None:
        """Initialize the use case with a Moodle service."""
        self.moodle_service = moodle_service

    def execute(self, person: Person) -> UserAccount:
        """Create the Moodle user account."""
        person.validate()
        return self.moodle_service.create_user(person)
