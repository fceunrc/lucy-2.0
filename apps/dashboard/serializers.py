# By Carlos Dagorret (c) - 2026
"""
Dashboard Serializers — Data transformation for frontend.

PersonDashboardSerializer:
  - Persona completa con cuentas anidadas.

AccountSummarySerializer:
  - Cuenta individual: id, service, account_id, status.
"""

from rest_framework import serializers

from apps.audit.models import AuditLog
from apps.persons.models import Person
from apps.user_accounts.models import UserAccount


class HealthServiceSerializer(serializers.Serializer):
    name = serializers.CharField()
    status = serializers.ChoiceField(choices=["ok", "error", "slow", "unknown"])
    details = serializers.CharField(allow_blank=True, default="")


class HealthSerializer(serializers.Serializer):
    services = HealthServiceSerializer(many=True)


class MetricsSerializer(serializers.Serializer):
    total_personas = serializers.IntegerField()
    by_type = serializers.DictField(child=serializers.IntegerField())
    accounts = serializers.DictField(child=serializers.IntegerField())
    errors_24h = serializers.DictField(child=serializers.IntegerField())


class AlertSerializer(serializers.Serializer):
    severity = serializers.ChoiceField(choices=["critical", "warning", "info"])
    message = serializers.CharField()
    timestamp = serializers.CharField()


class AlertsSerializer(serializers.Serializer):
    alerts = AlertSerializer(many=True)


class AccountSummarySerializer(serializers.ModelSerializer):
    """Resumen minimo de una cuenta para tabla/expansion en dashboard."""

    class Meta:
        model = UserAccount
        fields = ["id", "service", "account_id", "status"]


class PersonDashboardSerializer(serializers.ModelSerializer):
    """Persona con relacion accounts para render en DataTable de Personas."""

    accounts = AccountSummarySerializer(
        many=True,
        read_only=True,
        #source="accounts",
    )

    class Meta:
        model = Person
        fields = [
            "id",
            "dni",
            "nombre",
            "email_personal",
            "person_type",
            "status",
            "source",
            "created_at",
            "accounts",
        ]


class AuditLogSerializer(serializers.ModelSerializer):
    person = serializers.SerializerMethodField()
    timestamp = serializers.DateTimeField(source="created_at")

    class Meta:
        model = AuditLog
        fields = ["id", "timestamp", "person", "action", "status", "error_message"]

    def get_person(self, obj):
        return {"dni": obj.person.dni} if obj.person_id else None
