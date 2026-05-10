# By Carlos Dagorret (c) - 2026
from datetime import timedelta

from django.db.models import Count
from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.models import AuditLog
from apps.persons.models import Person
from apps.user_accounts.models import UserAccount
from src.domain.enums import AuditStatus


class MetricsAPIView(APIView):
    def get(self, request):
        by_type = {
            row["person_type"]: row["count"]
            for row in Person.objects.values("person_type").annotate(count=Count("id"))
        }
        accounts = {
            row["service"]: row["count"]
            for row in UserAccount.objects.filter(status="active")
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
