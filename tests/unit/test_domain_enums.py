# By Carlos Dagorret (c) - 2026
import pytest

from src.domain.enums import (
    PersonStatus,
    PersonType,
    ServiceType,
    UserAccountStatus,
)
from src.domain.enums import SERVICE_CHOICES, USER_ACCOUNT_STATUS_CHOICES


@pytest.mark.unit
class TestDomainEnums:
    def test_person_type_enum_values(self):
        assert PersonType.STUDENT.value == "student"
        assert PersonType.POSTGRADUATE.value == "postgraduate"
        assert PersonType.CIVILIAN.value == "civilian"

    def test_service_type_enum_values(self):
        assert ServiceType.TEAMS.value == "teams"
        assert ServiceType.MOODLE.value == "moodle"
        assert ServiceType.SIAL.value == "sial"
        assert ServiceType.EVELIA.value == "evelia"

    def test_person_status_enum_values(self):
        assert PersonStatus.ACTIVE.value == "active"
        assert PersonStatus.SUSPENDED.value == "suspended"
        assert PersonStatus.DELETED.value == "deleted"

    def test_user_account_status_enum_values(self):
        assert UserAccountStatus.ACTIVE.value == "active"
        assert UserAccountStatus.SUSPENDED.value == "suspended"
        assert UserAccountStatus.DELETED.value == "deleted"
        assert UserAccountStatus.PENDING.value == "pending"

    def test_choices_return_valid_values(self):
        service_values = {value for value, _ in SERVICE_CHOICES}
        status_values = {value for value, _ in USER_ACCOUNT_STATUS_CHOICES}
        assert service_values == {"teams", "moodle", "sial", "evelia"}
        assert status_values == {"active", "suspended", "deleted", "pending"}

    def test_str_methods(self):
        assert str(PersonType.STUDENT) == "student"
        assert str(ServiceType.TEAMS) == "teams"
        assert str(PersonStatus.ACTIVE) == "active"
        assert str(UserAccountStatus.PENDING) == "pending"
