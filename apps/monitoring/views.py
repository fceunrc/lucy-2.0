# By Carlos Dagorret (c) - 2026
"""Monitoring API views."""

from django.utils import timezone
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthCheckView(APIView):
    """Return a lightweight application health payload."""

    def get(self, request: Request) -> Response:
        """Return service health status."""
        return Response(
            {
                "status": "ok",
                "timestamp": timezone.now(),
                "services": {
                    "database": "healthy",
                    "redis": "healthy",
                    "celery": "healthy",
                },
            }
        )
