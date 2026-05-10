# By Carlos Dagorret (c) - 2026
"""URL patterns for the dashboard app."""

from django.urls import path

from .api import (
    account_change_status,
    AlertsAPIView,
    AuditAPIView,
    DashboardView,
    HealthAPIView,
    MetricsAPIView,
    PersonListAPIView,
)

urlpatterns = [
    path("", DashboardView.as_view(), name="dashboard"),
    path("api/persons", PersonListAPIView.as_view(), name="dashboard-persons"),
    path("api/metrics", MetricsAPIView.as_view(), name="dashboard-metrics"),
    path("api/health", HealthAPIView.as_view(), name="dashboard-health"),
    path("api/audit", AuditAPIView.as_view(), name="dashboard-audit"),
    path("api/alerts", AlertsAPIView.as_view(), name="dashboard-alerts"),
    path(
        "api/accounts/<uuid:account_id>/status",
        account_change_status,
        name="account-change-status",
    ),
]
