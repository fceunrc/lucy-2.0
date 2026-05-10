# By Carlos Dagorret (c) - 2026
from django.db.models import Q
from rest_framework.views import APIView

from apps.persons.models import Person
from apps.dashboard.serializers import PersonDashboardSerializer
from .common import DashboardPagination


class PersonListAPIView(APIView):
    def get(self, request):
        qs = Person.objects.prefetch_related("accounts").order_by("nombre")

        if q := request.query_params.get("search", "").strip():
            qs = qs.filter(Q(dni__icontains=q) | Q(nombre__icontains=q))
        if person_type := request.query_params.get("type", "").strip():
            qs = qs.filter(person_type=person_type)
        if status := request.query_params.get("status", "").strip():
            qs = qs.filter(status=status)
        if source := request.query_params.get("source", "").strip():
            qs = qs.filter(source=source)

        paginator = DashboardPagination()
        page = paginator.paginate_queryset(qs, request)
        return paginator.get_paginated_response(
            PersonDashboardSerializer(page, many=True).data
        )
