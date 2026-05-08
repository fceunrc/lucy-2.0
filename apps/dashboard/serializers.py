"""Dashboard serializers — read-only views over Person, UserAccount, AuditLog."""

from rest_framework import serializers

from apps.audit.models import AuditLog
from apps.persons.models import Person
from apps.user_accounts.models import UserAccount


class AccountSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = UserAccount
        fields = ["service", "account_id", "status"]


class PersonDashboardSerializer(serializers.ModelSerializer):
    accounts = AccountSummarySerializer(
        many=True,
        read_only=True,
        source="useraccount_set",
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
