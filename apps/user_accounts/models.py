"""
File: apps/user_accounts/models.py
Description: Django ORM model UserAccount.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

import uuid

from django.db import models

from apps.persons.models import Person
from src.domain.enums import ServiceType, UserAccountStatus
from src.domain.user_account import UserAccount as DomainUserAccount


class UserAccount(models.Model):
    """Persisted account created in an external service."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    person = models.ForeignKey(Person, on_delete=models.CASCADE)
    service = models.CharField(
        max_length=32,
        choices=[(service.value, service.name) for service in ServiceType],
    )
    account_id = models.CharField(max_length=255)
    status = models.CharField(
        max_length=32,
        choices=[(status.value, status.name) for status in UserAccountStatus],
        default=UserAccountStatus.ACTIVE.value,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        """Model metadata for user accounts."""

        unique_together = [("person", "service")]
        indexes = [
            models.Index(
                fields=["person", "service"], name="account_person_service_idx"
            ),
            models.Index(fields=["status"], name="account_status_idx"),
        ]
        ordering = ["person", "service"]

    def __str__(self) -> str:
        """Return a readable account label."""
        return f"{self.person_id}:{self.service}:{self.account_id}"

    def to_domain(self) -> DomainUserAccount:
        """Convert this Django model into a pure domain entity."""
        return DomainUserAccount(
            id=str(self.id),
            person_id=str(self.person_id),
            service=ServiceType(self.service),
            account_id=self.account_id,
            status=UserAccountStatus(self.status),
            created_at=self.created_at,
        )
