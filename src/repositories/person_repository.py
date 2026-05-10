# By Carlos Dagorret (c) - 2026
"""
File: src/repositories/person_repository.py
Description: Contrato e implementación in-memory de personas.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

from typing import Dict, List, Protocol

from src.domain.exceptions import PersonNotFound
from src.domain.person import Person
from src.repositories.base import Repository


class PersonRepository(Repository[Person], Protocol):
    """Repository contract for person entities."""

    def get_by_dni(self, dni: str) -> Person:
        """Return a person by DNI."""

    def list_all(self) -> List[Person]:
        """Return all known persons."""


class InMemoryPersonRepository:
    """In-memory person repository for tests and local workflows."""

    def __init__(self) -> None:
        """Initialize an empty repository."""
        self._people_by_id: Dict[str, Person] = {}
        self._ids_by_dni: Dict[str, str] = {}

    def get_by_id(self, entity_id: str) -> Person:
        """Return a person by id."""
        try:
            return self._people_by_id[entity_id]
        except KeyError as exc:
            raise PersonNotFound(f"Person not found: {entity_id}") from exc

    def get_by_dni(self, dni: str) -> Person:
        """Return a person by DNI."""
        try:
            return self.get_by_id(self._ids_by_dni[dni])
        except KeyError as exc:
            raise PersonNotFound(f"Person not found for DNI: {dni}") from exc

    def list_all(self) -> List[Person]:
        """Return all known persons."""
        return list(self._people_by_id.values())

    def save(self, entity: Person) -> Person:
        """Persist and return a person."""
        entity.validate()
        self._people_by_id[entity.id] = entity
        self._ids_by_dni[entity.dni] = entity.id
        return entity

    def delete(self, entity_id: str) -> None:
        """Delete a person by id."""
        person = self.get_by_id(entity_id)
        del self._people_by_id[entity_id]
        self._ids_by_dni.pop(person.dni, None)
