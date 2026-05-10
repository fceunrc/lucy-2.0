# By Carlos Dagorret (c) - 2026
import time

from django.conf import settings
from django.db import connection
from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.monitoring.models import CircuitBreakerStatus, ServiceMetric


def _pg_check() -> dict:
    try:
        t0 = time.monotonic()
        with connection.cursor() as cur:
            cur.execute("SELECT 1")
        ms = (time.monotonic() - t0) * 1000
        return {"name": "PostgreSQL", "status": "ok", "details": f"Conectado | {ms:.1f}ms"}
    except Exception as exc:
        return {"name": "PostgreSQL", "status": "error", "details": str(exc)[:120]}


def _redis_check() -> dict:
    try:
        import redis as redis_lib

        t0 = time.monotonic()
        conn = redis_lib.from_url(settings.CELERY_BROKER_URL, socket_connect_timeout=2)
        conn.ping()
        ms = (time.monotonic() - t0) * 1000
        return {"name": "Redis", "status": "ok", "details": f"Ping OK | {ms:.1f}ms"}
    except Exception as exc:
        return {"name": "Redis", "status": "error", "details": str(exc)[:120]}


def _svc_check(svc_key: str, label: str) -> dict:
    try:
        cb = CircuitBreakerStatus.objects.filter(service=svc_key).first()
        if cb and cb.state != "closed":
            return {
                "name": label,
                "status": "error",
                "details": f"Circuit {cb.state} | {cb.failure_count} fallos",
            }
        last = ServiceMetric.objects.filter(service=svc_key).order_by("-timestamp").first()
        if last:
            ago = int((timezone.now() - last.timestamp).total_seconds() / 60)
            status = "ok" if last.status == "success" else "slow"
            return {
                "name": label,
                "status": status,
                "details": f"Último check hace {ago} min | {last.response_time_ms}ms",
            }
        return {"name": label, "status": "unknown", "details": "Sin métricas registradas"}
    except Exception as exc:
        return {"name": label, "status": "error", "details": str(exc)[:120]}


def _mock_services_check() -> list[dict]:
    try:
        import requests as req_lib

        t0 = time.monotonic()
        response = req_lib.get(f"{settings.MOCK_SERVER_URL}/health", timeout=2)
        ms = (time.monotonic() - t0) * 1000
        if response.status_code == 200:
            svc_names = {"teams": "Teams API", "moodle": "Moodle API", "sial": "SIAL API"}
            listed = response.json().get("services", list(svc_names.keys()))
            return [
                {"name": svc_names.get(service, service), "status": "ok", "details": f"Mock OK | {ms:.1f}ms"}
                for service in listed
            ]
    except Exception:
        pass
    return [
        _svc_check("teams", "Teams API"),
        _svc_check("moodle", "Moodle API"),
        _svc_check("sial", "SIAL API"),
    ]


class HealthAPIView(APIView):
    def get(self, request):
        return Response(
            {
                "services": [
                    _pg_check(),
                    _redis_check(),
                    *_mock_services_check(),
                ]
            }
        )
