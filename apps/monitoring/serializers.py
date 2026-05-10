# By Carlos Dagorret (c) - 2026
"""Serializers for monitoring API resources."""

from rest_framework import serializers

from apps.monitoring.models import CircuitBreakerStatus, ServiceMetric
from src.domain.enums import CircuitState, ServiceType


class ServiceMetricSerializer(serializers.ModelSerializer):
    """Serialize service metric rows."""

    service = serializers.ChoiceField(
        choices=[(service.value, service.name) for service in ServiceType]
    )

    class Meta:
        """Serializer metadata for service metrics."""

        model = ServiceMetric
        fields = [
            "id",
            "service",
            "action",
            "status",
            "response_time_ms",
            "error_type",
            "timestamp",
        ]
        read_only_fields = ["id", "timestamp"]


class CircuitBreakerStatusSerializer(serializers.ModelSerializer):
    """Serialize circuit breaker status rows."""

    service = serializers.ChoiceField(
        choices=[(service.value, service.name) for service in ServiceType]
    )
    state = serializers.ChoiceField(
        choices=[(state.value, state.name) for state in CircuitState]
    )

    class Meta:
        """Serializer metadata for circuit breaker states."""

        model = CircuitBreakerStatus
        fields = [
            "id",
            "service",
            "state",
            "failure_count",
            "failure_threshold",
            "last_failure_at",
            "updated_at",
        ]
        read_only_fields = ["id", "updated_at"]
