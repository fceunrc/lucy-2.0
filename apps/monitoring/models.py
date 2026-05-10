# By Carlos Dagorret (c) - 2026
"""Monitoring models for service metrics and circuit breakers."""

import uuid

from django.db import models

from src.domain.enums import CircuitState, ServiceType


class ServiceMetric(models.Model):
    """Metric captured for an external service call."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    service = models.CharField(
        max_length=32,
        choices=[(service.value, service.name) for service in ServiceType],
    )
    action = models.CharField(max_length=128)
    status = models.CharField(max_length=32)
    response_time_ms = models.IntegerField()
    error_type = models.CharField(max_length=255, null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        """Model metadata for service metrics."""

        indexes = [
            models.Index(
                fields=["service", "timestamp"], name="metric_service_ts_idx"
            ),
            models.Index(fields=["status"], name="metric_status_idx"),
        ]
        ordering = ["-timestamp"]

    def __str__(self) -> str:
        """Return a readable metric label."""
        return f"{self.service}:{self.action}:{self.status}"


class CircuitBreakerStatus(models.Model):
    """Persisted status for a service circuit breaker."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    service = models.CharField(
        max_length=32,
        unique=True,
        choices=[(service.value, service.name) for service in ServiceType],
    )
    state = models.CharField(
        max_length=32,
        choices=[(state.value, state.name) for state in CircuitState],
        default=CircuitState.CLOSED.value,
    )
    failure_count = models.IntegerField(default=0)
    failure_threshold = models.IntegerField(default=5)
    last_failure_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        """Model metadata for circuit breaker status rows."""

        ordering = ["service"]

    def __str__(self) -> str:
        """Return a readable circuit breaker label."""
        return f"{self.service}:{self.state}"
