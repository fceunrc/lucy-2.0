"""Dashboard views — TemplateView + read-only JSON APIs."""

import time
from datetime import timedelta

from django.conf import settings
from django.db import connection
from django.db.models import Count, Q
from django.utils import timezone
from django.views.generic import TemplateView
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.models import AuditLog
from apps.monitoring.models import CircuitBreakerStatus, ServiceMetric
from apps.persons.models import Person
from apps.user_accounts.models import UserAccount
from src.domain.enums import AuditStatus

from .serializers import AuditLogSerializer, PersonDashboardSerializer


class _Pagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100


# ---------------------------------------------------------------------------
# Template view
# ---------------------------------------------------------------------------


class DashboardView(TemplateView):
    template_name = "dashboard/index.html"


# ---------------------------------------------------------------------------
# Persons
# ---------------------------------------------------------------------------


class PersonListAPIView(APIView):
    def get(self, request):
        qs = Person.objects.prefetch_related("useraccount_set").order_by("nombre")

        if q := request.query_params.get("search", "").strip():
            qs = qs.filter(Q(dni__icontains=q) | Q(nombre__icontains=q))
        if t := request.query_params.get("type", "").strip():
            qs = qs.filter(person_type=t)
        if s := request.query_params.get("status", "").strip():
            qs = qs.filter(status=s)
        if src := request.query_params.get("source", "").strip():
            qs = qs.filter(source=src)

        paginator = _Pagination()
        page = paginator.paginate_queryset(qs, request)
        return paginator.get_paginated_response(
            PersonDashboardSerializer(page, many=True).data
        )


# ---------------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------------


class MetricsAPIView(APIView):
    def get(self, request):
        by_type = {
            r["person_type"]: r["count"]
            for r in Person.objects.values("person_type").annotate(count=Count("id"))
        }
        accounts = {
            r["service"]: r["count"]
            for r in UserAccount.objects.filter(status="active")
            .values("service")
            .annotate(count=Count("id"))
        }
        since = timezone.now() - timedelta(hours=24)
        errors_by_svc: dict[str, int] = {"teams": 0, "moodle": 0, "sial": 0}
        for action in AuditLog.objects.filter(
            status=AuditStatus.FAILED, created_at__gte=since
        ).values_list("action", flat=True):
            for svc in errors_by_svc:
                if svc in action.lower():
                    errors_by_svc[svc] += 1
                    break

        return Response(
            {
                "total_personas": Person.objects.count(),
                "by_type": by_type,
                "accounts": accounts,
                "errors_24h": errors_by_svc,
            }
        )


# ---------------------------------------------------------------------------
# Health
# ---------------------------------------------------------------------------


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
        r = redis_lib.from_url(settings.CELERY_BROKER_URL, socket_connect_timeout=2)
        r.ping()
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
        last = (
            ServiceMetric.objects.filter(service=svc_key).order_by("-timestamp").first()
        )
        if last:
            ago = int((timezone.now() - last.timestamp).total_seconds() / 60)
            st = "ok" if last.status == "success" else "slow"
            return {
                "name": label,
                "status": st,
                "details": f"Último check hace {ago} min | {last.response_time_ms}ms",
            }
        return {"name": label, "status": "unknown", "details": "Sin métricas registradas"}
    except Exception as exc:
        return {"name": label, "status": "error", "details": str(exc)[:120]}


def _mock_services_check() -> list[dict]:
    """Probe the mock server; return all-OK entries or fall back to DB checks."""
    try:
        import requests as req_lib

        t0 = time.monotonic()
        resp = req_lib.get(
            f"{settings.MOCK_SERVER_URL}/health",
            timeout=2,
        )
        ms = (time.monotonic() - t0) * 1000
        if resp.status_code == 200:
            svc_names = {"teams": "Teams API", "moodle": "Moodle API", "sial": "SIAL API"}
            listed = resp.json().get("services", list(svc_names.keys()))
            return [
                {"name": svc_names.get(s, s), "status": "ok", "details": f"Mock OK | {ms:.1f}ms"}
                for s in listed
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


# ---------------------------------------------------------------------------
# Audit
# ---------------------------------------------------------------------------


class AuditAPIView(APIView):
    def get(self, request):
        qs = AuditLog.objects.select_related("person")

        if q := request.query_params.get("search", "").strip():
            qs = qs.filter(person__dni__icontains=q)
        if df := request.query_params.get("date_from", "").strip():
            qs = qs.filter(created_at__date__gte=df)
        if dt := request.query_params.get("date_to", "").strip():
            qs = qs.filter(created_at__date__lte=dt)

        paginator = _Pagination()
        page = paginator.paginate_queryset(qs, request)
        return paginator.get_paginated_response(
            AuditLogSerializer(page, many=True).data
        )


# ---------------------------------------------------------------------------
# Alerts
# ---------------------------------------------------------------------------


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

        alerts.sort(key=lambda a: a["timestamp"], reverse=True)
        return Response({"alerts": alerts[:30]})
