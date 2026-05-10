# By Carlos Dagorret (c) - 2026
"""Django admin configuration for audit logs."""

from django.contrib import admin

from apps.audit.models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    """Admin registration for audit log entries."""

    list_display = ["action", "status", "person", "created_at"]
    list_filter = ["action", "status", "created_at"]
    search_fields = [
        "person__dni",
        "person__nombre",
        "error_type",
        "error_message",
    ]
    readonly_fields = ["id", "created_at"]
