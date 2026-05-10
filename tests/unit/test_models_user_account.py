# By Carlos Dagorret (c) - 2026
import pytest
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError

from apps.user_accounts.models import UserAccount
from src.domain.enums import ServiceType, UserAccountStatus


@pytest.mark.unit
@pytest.mark.django_db
class TestUserAccountModel:
    def test_user_account_creation(self, test_person):
        account = UserAccount.objects.create(
            person=test_person,
            service=ServiceType.TEAMS.value,
            account_id="a99999999@eco.unrc.edu.ar",
            status=UserAccountStatus.ACTIVE.value,
        )
        assert account.id is not None
        assert account.person_id == test_person.id

    def test_unique_together_person_service_constraint(self, test_person):
        UserAccount.objects.create(
            person=test_person,
            service=ServiceType.TEAMS.value,
            account_id="u1",
            status=UserAccountStatus.ACTIVE.value,
        )
        with pytest.raises(IntegrityError):
            UserAccount.objects.create(
                person=test_person,
                service=ServiceType.TEAMS.value,
                account_id="u2",
                status=UserAccountStatus.ACTIVE.value,
            )

    def test_clean_validation(self, test_person):
        account = UserAccount(
            person=test_person,
            service="invalid",
            account_id="x",
            status=UserAccountStatus.ACTIVE.value,
        )
        with pytest.raises(DjangoValidationError):
            account.clean()

    def test_service_choices(self):
        valid_services = {choice[0] for choice in UserAccount._meta.get_field("service").choices}
        assert {"teams", "moodle", "sial", "evelia"}.issubset(valid_services)

    def test_status_choices(self):
        account = UserAccount(
            service=ServiceType.TEAMS.value,
            status="active",
        )
        valid_statuses = {choice[0] for choice in account.get_status_choices()}
        assert valid_statuses == {"active", "blocked", "suspended"}

    def test_related_name_accounts(self, test_person):
        account = UserAccount.objects.create(
            person=test_person,
            service=ServiceType.MOODLE.value,
            account_id="a99999999",
            status=UserAccountStatus.ACTIVE.value,
        )
        assert list(test_person.accounts.all()) == [account]

    def test_str_method(self, test_person):
        account = UserAccount.objects.create(
            person=test_person,
            service=ServiceType.TEAMS.value,
            account_id="a99999999@eco.unrc.edu.ar",
            status=UserAccountStatus.ACTIVE.value,
        )
        assert str(account).startswith(f"{test_person.dni} -")
