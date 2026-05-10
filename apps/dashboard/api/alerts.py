# By Carlos Dagorret (c) - 2026
from datetime import timedelta

from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.models import AuditLog
from apps.monitoring.models import CircuitBreakerStatus
from src.domain.enums import AuditStatus


class AlertsAPIView(APIView):
    def get(self, request):
        alerts: list[dict] = []

        for cb in CircuitBreakerStatus.objects.filter(state="open"):
            alerts.append(
                {
                    "severity": "critical",
                    "message": f"{cb.service.title()} API caída ({cb.failure_count} fallos consecutivos)",
                    "timestamp": cb.updated_at.isoformat(),
                }
            )
        for cb in CircuitBreakerStatus.objects.filter(state="half_open"):
            alerts.append(
                {
                    "severity": "warning",
                    "message": f"{cb.service.title()} API recuperándose (semi-abierto)",
                    "timestamp": cb.updated_at.isoformat(),
                }
            )

        since_1h = timezone.now() - timedelta(hours=1)
        for log in (
            AuditLog.objects.filter(
                status=AuditStatus.FAILED, created_at__gte=since_1h
            ).order_by("-created_at")[:10]
        ):
            alerts.append(
                {
                    "severity": "warning",
                    "message": log.error_message or f"Error en acción: {log.action}",
                    "timestamp": log.created_at.isoformat(),
                }
            )

        since_6h = timezone.now() - timedelta(hours=6)
        for log in (
            AuditLog.objects.filter(
                status=AuditStatus.SUCCESS,
                action__in=["run_saga", "create_person"],
                created_at__gte=since_6h,
            ).order_by("-created_at")[:3]
        ):
            alerts.append(
                {
                    "severity": "info",
                    "message": f"{log.action.replace('_', ' ').title()} completado",
                    "timestamp": log.created_at.isoformat(),
                }
            )

        alerts.sort(key=lambda alert: alert["timestamp"], reverse=True)
        return Response({"alerts": alerts[:30]})
