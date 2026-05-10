# By Carlos Dagorret (c) - 2026
"""Backward-compatible exports for dashboard views."""

from .api import (
    account_change_status,
    AlertsAPIView,
    AuditAPIView,
    DashboardView,
    HealthAPIView,
    MetricsAPIView,
    PersonListAPIView,
)

__all__ = [
    "DashboardView",
    "PersonListAPIView",
    "MetricsAPIView",
    "HealthAPIView",
    "AuditAPIView",
    "AlertsAPIView",
    "account_change_status",
]
