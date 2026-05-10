# By Carlos Dagorret (c) - 2026
"""
File: src/repositories/base.py
Description: Protocolo base para repositorios.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

from typing import Protocol, TypeVar

T = TypeVar("T")


class Repository(Protocol[T]):
    """Minimal repository contract."""

    def get_by_id(self, entity_id: str) -> T:
        """Return an entity by its identifier."""

    def save(self, entity: T) -> T:
        """Persist and return an entity."""

    def delete(self, entity_id: str) -> None:
        """Delete an entity by its identifier."""
