# By Carlos Dagorret (c) - 2026
"""Django admin configuration for monitoring models."""

from django.contrib import admin

from apps.monitoring.models import CircuitBreakerStatus, ServiceMetric


@admin.register(ServiceMetric)
class ServiceMetricAdmin(admin.ModelAdmin):
    """Admin registration for service metrics."""

    list_display = [
        "service",
        "action",
        "status",
        "response_time_ms",
        "timestamp",
    ]
    list_filter = ["service", "status", "timestamp"]
    search_fields = ["service", "action", "error_type"]
    readonly_fields = ["id", "timestamp"]


@admin.register(CircuitBreakerStatus)
class CircuitBreakerStatusAdmin(admin.ModelAdmin):
    """Admin registration for circuit breaker state."""

    list_display = [
        "service",
        "state",
        "failure_count",
        "failure_threshold",
        "updated_at",
    ]
    list_filter = ["service", "state", "updated_at"]
    readonly_fields = ["id", "updated_at"]
