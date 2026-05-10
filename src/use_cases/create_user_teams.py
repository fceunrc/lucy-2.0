# By Carlos Dagorret (c) - 2026
"""
File: src/use_cases/create_user_teams.py
Description: Use case para crear usuario en Teams.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

from src.domain.person import Person
from src.domain.user_account import UserAccount
from src.services.teams import TeamsService


class CreateUserTeams:
    """Create a Microsoft Teams account for a person."""

    def __init__(self, teams_service: TeamsService) -> None:
        """Initialize the use case with a Teams service."""
        self.teams_service = teams_service

    def execute(self, person: Person) -> UserAccount:
        """Create the Teams user account."""
        person.validate()
        return self.teams_service.create_user(person)
