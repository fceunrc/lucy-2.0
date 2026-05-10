# By Carlos Dagorret (c) - 2026
import pytest

from apps.audit.models import AuditLog
from apps.dashboard.serializers import (
    AccountSummarySerializer,
    AlertSerializer,
    HealthSerializer,
    MetricsSerializer,
    PersonDashboardSerializer,
)
from apps.user_accounts.models import UserAccount
from src.domain.enums import AuditActionType, AuditStatus, ServiceType, UserAccountStatus


@pytest.mark.unit
@pytest.mark.django_db
class TestDashboardSerializers:
    def test_person_dashboard_serializer_with_nested_accounts(self, test_person):
        UserAccount.objects.create(
            person=test_person,
            service=ServiceType.TEAMS.value,
            account_id="a99999999@eco.unrc.edu.ar",
            status=UserAccountStatus.ACTIVE.value,
        )
        data = PersonDashboardSerializer(test_person).data
        assert data["dni"] == test_person.dni
        assert isinstance(data["accounts"], list)
        assert data["accounts"][0]["service"] == "teams"

    def test_account_summary_serializer(self, test_person):
        account = UserAccount.objects.create(
            person=test_person,
            service=ServiceType.MOODLE.value,
            account_id="a99999999",
            status=UserAccountStatus.ACTIVE.value,
        )
        data = AccountSummarySerializer(account).data
        assert set(data.keys()) == {"id", "service", "account_id", "status"}

    def test_health_serializer(self):
        payload = {"services": [{"name": "PostgreSQL", "status": "ok", "details": "Connected"}]}
        serializer = HealthSerializer(data=payload)
        assert serializer.is_valid(), serializer.errors

    def test_metrics_serializer(self):
        payload = {
            "total_personas": 10,
            "by_type": {"student": 5},
            "accounts": {"teams": 3},
            "errors_24h": {"teams": 0},
        }
        serializer = MetricsSerializer(data=payload)
        assert serializer.is_valid(), serializer.errors

    def test_alert_serializer(self):
        payload = {
            "severity": "critical",
            "message": "Teams API caída",
            "timestamp": "2026-05-09T10:00:00Z",
        }
        serializer = AlertSerializer(data=payload)
        assert serializer.is_valid(), serializer.errors

    def test_output_format_fields_and_types(self, test_person):
        AuditLog.objects.create(
            person=test_person,
            action=AuditActionType.CREATE_PERSON.value,
            status=AuditStatus.SUCCESS.value,
        )
        data = PersonDashboardSerializer(test_person).data
        expected_fields = {
            "id",
            "dni",
            "nombre",
            "email_personal",
            "person_type",
            "status",
            "source",
            "created_at",
            "accounts",
        }
        assert set(data.keys()) == expected_fields
        assert isinstance(data["accounts"], list)
