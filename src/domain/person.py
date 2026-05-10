# By Carlos Dagorret (c) - 2026
"""
File: src/domain/person.py
Description: Modelos de dominio para personas.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from src.domain.enums import DataSource, PersonStatus, PersonType
from src.domain.exceptions import InvalidDNI, InvalidEmail, ValidationError


@dataclass
class Person:
    """Person registered in Lucy independently of persistence concerns."""

    id: str
    dni: str
    nombre: str
    email_personal: str
    person_type: PersonType
    status: PersonStatus = PersonStatus.ACTIVE
    source: DataSource = DataSource.MANUAL
    created_at: Optional[datetime] = None

    def validate(self) -> None:
        """Validate the person domain invariants."""
        if (
            not self.dni
            or not self.dni.isdigit()
            or not 7 <= len(self.dni) <= 9
        ):
            raise InvalidDNI("DNI must contain 7 to 9 digits")
        if not self.email_personal or "@" not in self.email_personal:
            raise InvalidEmail("Personal email must be valid")
        if not self.nombre.strip():
            raise ValidationError("Person name is required")
        if not isinstance(self.person_type, PersonType):
            raise ValidationError("person_type must be a PersonType")
        if not isinstance(self.status, PersonStatus):
            raise ValidationError("status must be a PersonStatus")
        if not isinstance(self.source, DataSource):
            raise ValidationError("source must be a DataSource")

    def is_active(self) -> bool:
        """Return whether the person can currently use services."""
        return self.status is PersonStatus.ACTIVE

    def can_be_reactivated(self) -> bool:
        """Return whether the person can move back to active state."""
        return self.status is PersonStatus.SUSPENDED


@dataclass
class Student(Person):
    """Student person entity."""

    person_type: PersonType = PersonType.STUDENT


@dataclass
class Postgraduate(Person):
    """Postgraduate person entity."""

    person_type: PersonType = PersonType.POSTGRADUATE


@dataclass
class Civilian(Person):
    """Civilian person entity."""

    person_type: PersonType = PersonType.CIVILIAN
