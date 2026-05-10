# By Carlos Dagorret (c) - 2026
from rest_framework.views import APIView

from apps.audit.models import AuditLog
from apps.dashboard.serializers import AuditLogSerializer
from .common import DashboardPagination


class AuditAPIView(APIView):
    def get(self, request):
        qs = AuditLog.objects.select_related("person")

        if q := request.query_params.get("search", "").strip():
            qs = qs.filter(person__dni__icontains=q)
        if date_from := request.query_params.get("date_from", "").strip():
            qs = qs.filter(created_at__date__gte=date_from)
        if date_to := request.query_params.get("date_to", "").strip():
            qs = qs.filter(created_at__date__lte=date_to)

        paginator = DashboardPagination()
        page = paginator.paginate_queryset(qs, request)
        return paginator.get_paginated_response(
            AuditLogSerializer(page, many=True).data
        )
