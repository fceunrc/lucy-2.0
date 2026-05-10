# By Carlos Dagorret (c) - 2026
"""
File: src/use_cases/create_user.py
Description: Use case genérico para crear cuentas.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

from dataclasses import dataclass
from typing import Mapping, Protocol

from src.domain.enums import ServiceType, validate_service
from src.domain.exceptions import ServiceNotAvailable
from src.domain.person import Person
from src.domain.user_account import UserAccount
from src.repositories.person_repository import PersonRepository


class UserProvisioningService(Protocol):
    """Protocol for services capable of creating user accounts."""

    def create_user(self, person: Person) -> UserAccount:
        """Create a user account for the supplied person."""


@dataclass(frozen=True)
class CreateUserRequest:
    """Input data for the generic create-user use case."""

    person_id: str
    service: ServiceType


class CreateUser:
    """Create a user account in one selected external service."""

    def __init__(
        self,
        persons: PersonRepository,
        services: Mapping[ServiceType, UserProvisioningService],
    ) -> None:
        """Initialize the use case with repositories and services."""
        self.persons = persons
        self.services = services

    def execute(self, request: CreateUserRequest) -> UserAccount:
        """Create the requested user account."""
        service_type = validate_service(request.service)
        person = self.persons.get_by_id(request.person_id)
        person.validate()
        service = self.services.get(service_type)
        if service is None:
            raise ServiceNotAvailable(
                f"Service not configured: {service_type.value}"
            )
        return service.create_user(person)
