# By Carlos Dagorret (c) - 2026
"""Audit models for Lucy 2.0."""

import uuid

from django.conf import settings
from django.db import models

from apps.persons.models import Person
from src.domain.enums import AuditActionType, AuditStatus


class AuditLog(models.Model):
    """Immutable audit event for important Lucy actions."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    person = models.ForeignKey(
        Person, null=True, blank=True, on_delete=models.SET_NULL
    )
    action = models.CharField(
        max_length=64,
        choices=[(action.value, action.name) for action in AuditActionType],
    )
    status = models.CharField(
        max_length=32,
        choices=[(status.value, status.name) for status in AuditStatus],
    )
    details = models.JSONField(default=dict, blank=True)
    extra_data = models.JSONField(default=dict, blank=True)
    error_type = models.CharField(max_length=255, null=True, blank=True)
    error_message = models.TextField(null=True, blank=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        """Model metadata for audit logs."""

        indexes = [
            models.Index(
                fields=["action", "status"], name="audit_action_status_idx"
            ),
            models.Index(fields=["created_at"], name="audit_created_at_idx"),
        ]
        ordering = ["-created_at"]

    def __str__(self) -> str:
        """Return a readable audit event label."""
        return f"{self.action}:{self.status}"
