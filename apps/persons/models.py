# By Carlos Dagorret (c) - 2026
"""
File: apps/persons/models.py
Description: Django ORM model Person y conversión a dominio.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

import uuid

from django.db import models

from src.domain.enums import DataSource, PersonStatus, PersonType
from src.domain.person import Person as DomainPerson


class Person(models.Model):
    """Persisted person record."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    dni = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=255)
    email_personal = models.EmailField()
    person_type = models.CharField(
        max_length=32,
        choices=[
            (person_type.value, person_type.name) for person_type in PersonType
        ],
    )
    status = models.CharField(
        max_length=32,
        choices=[(status.value, status.name) for status in PersonStatus],
        default=PersonStatus.ACTIVE.value,
    )
    source = models.CharField(
        max_length=32,
        choices=[(source.value, source.name) for source in DataSource],
        default=DataSource.MANUAL.value,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        """Model metadata for persons."""

        unique_together = [("dni",)]
        indexes = [
            models.Index(fields=["dni"], name="person_dni_idx"),
            models.Index(
                fields=["person_type", "status"], name="person_type_status_idx"
            ),
            models.Index(fields=["created_at"], name="person_created_at_idx"),
        ]
        ordering = ["nombre"]

    def __str__(self) -> str:
        """Return a readable person label."""
        return f"{self.dni} - {self.nombre}"

    def to_domain(self) -> DomainPerson:
        """Convert this Django model into a pure domain entity."""
        return DomainPerson(
            id=str(self.id),
            dni=self.dni,
            nombre=self.nombre,
            email_personal=self.email_personal,
            person_type=PersonType(self.person_type),
            status=PersonStatus(self.status),
            source=DataSource(self.source),
            created_at=self.created_at,
        )
