"""Monitoring API routes."""

from django.urls import path

from apps.monitoring import views

urlpatterns = [
    path("", views.HealthCheckView.as_view(), name="health"),
]
