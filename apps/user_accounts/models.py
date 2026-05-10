# By Carlos Dagorret (c) - 2026
"""
File: apps/user_accounts/models.py
Description: Django ORM model UserAccount.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

import uuid

from django.core.exceptions import ValidationError
from django.db import models

from apps.audit.models import AuditLog
from apps.persons.models import Person
from src.domain.enums import (
    AuditActionType,
    AuditStatus,
    SERVICE_CHOICES,
    ServiceType,
    UserAccountStatus,
)
from src.domain.user_account import UserAccount as DomainUserAccount

TEAMS_STATUS_CHOICES = [
    ("active", "Active"),
    ("blocked", "Blocked"),
    ("suspended", "Suspended"),
]

MOODLE_STATUS_CHOICES = [
    ("active", "Active"),
    ("inactive", "Inactive"),
]

SIAL_STATUS_CHOICES = [
    ("active", "Active"),
    ("graduated", "Graduated"),
    ("abandoned", "Abandoned"),
]

EVELIA_STATUS_CHOICES = [
    ("active", "Active"),
]

STATUS_CHOICES_MAP = {
    "teams": TEAMS_STATUS_CHOICES,
    "moodle": MOODLE_STATUS_CHOICES,
    "sial": SIAL_STATUS_CHOICES,
    "evelia": EVELIA_STATUS_CHOICES,
}


class UserAccount(models.Model):
    """Persisted account created in an external service."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    person = models.ForeignKey(
        Person,
        on_delete=models.CASCADE,
        related_name="accounts",
    )
    service = models.CharField(
        max_length=32,
        choices=SERVICE_CHOICES,
    )
    account_id = models.CharField(max_length=255)
    status = models.CharField(
        max_length=20,
        default=UserAccountStatus.ACTIVE.value,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        """Model metadata for user accounts."""

        db_table = "user_accounts"
        verbose_name_plural = "User accounts"
        unique_together = [("person", "service")]
        indexes = [
            models.Index(
                fields=["person", "service"], name="account_person_service_idx"
            ),
            models.Index(fields=["service", "status"], name="account_service_status_idx"),
            models.Index(fields=["created_at"], name="account_created_idx"),
        ]
        ordering = ["-created_at"]

    def __str__(self) -> str:
        """Return a readable account label."""
        person_dni = self.person.dni if self.person_id else "No person"
        return f"{person_dni} - {self.get_service_display()}"

    def clean(self) -> None:
        """Validate person, service and status fields."""
        super().clean()

        if self.person_id is None:
            raise ValidationError({"person": "person no puede ser None"})

        valid_services = {value for value, _ in SERVICE_CHOICES}
        if self.service not in valid_services:
            raise ValidationError({"service": "service invalido"})

        valid_choices = dict(STATUS_CHOICES_MAP.get(self.service, []))
        if self.status not in valid_choices:
            raise ValidationError(
                {"status": f"Status {self.status} invalid for {self.service}"}
            )

    def get_status_choices(self):
        """Return allowed status choices for this account service."""
        return STATUS_CHOICES_MAP.get(self.service, [])

    def get_status_display(self) -> str:
        """Return the label for the current service-specific status."""
        return dict(self.get_status_choices()).get(self.status, self.status)

    def change_status(self, new_status, user=None):
        """Change account status and write audit entry."""
        if new_status == self.status:
            return False

        old_status = self.status
        self.status = new_status
        self.full_clean()
        self.save(update_fields=["status", "updated_at"])

        AuditLog.objects.create(
            person=self.person,
            action=AuditActionType.ACCOUNT_STATUS_CHANGE.value,
            details={
                "service": self.service,
                "old_status": old_status,
                "new_status": new_status,
                "account_id": self.account_id,
            },
            status=AuditStatus.SUCCESS.value,
            user=user,
        )
        return True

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
