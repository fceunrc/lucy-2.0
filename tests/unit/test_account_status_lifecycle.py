# By Carlos Dagorret (c) - 2026
from __future__ import annotations

from django.contrib.admin.sites import AdminSite
from django.contrib.auth import get_user_model
from django.test import RequestFactory
import pytest

from apps.audit.models import AuditLog
from apps.user_accounts.admin import UserAccountAdmin
from apps.user_accounts.models import UserAccount
from src.domain.enums import AuditActionType, ServiceType, UserAccountStatus


@pytest.mark.unit
@pytest.mark.django_db
class TestAccountStatusLifecycle:
    def test_change_status_teams_active_to_blocked(self, test_person):
        account = UserAccount.objects.create(
            person=test_person,
            service=ServiceType.TEAMS.value,
            account_id="a99999999@eco.unrc.edu.ar",
            status="active",
        )
        changed = account.change_status("blocked")
        account.refresh_from_db()
        assert changed is True
        assert account.status == "blocked"

    def test_change_status_teams_blocked_to_active(self, test_person):
        account = UserAccount.objects.create(
            person=test_person,
            service=ServiceType.TEAMS.value,
            account_id="a99999999@eco.unrc.edu.ar",
            status="blocked",
        )
        changed = account.change_status("active")
        account.refresh_from_db()
        assert changed is True
        assert account.status == "active"

    def test_change_status_moodle_active_to_inactive(self, test_person):
        account = UserAccount.objects.create(
            person=test_person,
            service=ServiceType.MOODLE.value,
            account_id="a99999999",
            status="active",
        )
        changed = account.change_status("inactive")
        account.refresh_from_db()
        assert changed is True
        assert account.status == "inactive"

    def test_change_status_invalid_status_rejected(self, test_person):
        account = UserAccount.objects.create(
            person=test_person,
            service=ServiceType.MOODLE.value,
            account_id="a99999999",
            status="active",
        )
        with pytest.raises(Exception):
            account.change_status("blocked")

    def test_change_status_audited(self, test_person):
        account = UserAccount.objects.create(
            person=test_person,
            service=ServiceType.TEAMS.value,
            account_id="a99999999@eco.unrc.edu.ar",
            status="active",
        )
        account.change_status("blocked")
        audit = AuditLog.objects.filter(
            person=test_person,
            action=AuditActionType.ACCOUNT_STATUS_CHANGE.value,
        ).latest("created_at")
        assert audit.status == "success"
        assert audit.details["old_status"] == "active"
        assert audit.details["new_status"] == "blocked"

    def test_api_patch_account_status(self, client, test_person):
        account = UserAccount.objects.create(
            person=test_person,
            service=ServiceType.TEAMS.value,
            account_id="a99999999@eco.unrc.edu.ar",
            status="active",
        )
        response = client.patch(
            f"/dashboard/api/accounts/{account.id}/status",
            data='{"status":"blocked"}',
            content_type="application/json",
        )
        assert response.status_code == 200
        account.refresh_from_db()
        assert account.status == "blocked"

    def test_admin_action_block_teams(self, test_person, admin_user):
        account = UserAccount.objects.create(
            person=test_person,
            service=ServiceType.TEAMS.value,
            account_id="a99999999@eco.unrc.edu.ar",
            status="active",
        )
        admin = UserAccountAdmin(UserAccount, AdminSite())
        request = RequestFactory().post("/")
        request.user = admin_user
        admin.message_user = lambda *args, **kwargs: None
        admin.action_block_teams(request, UserAccount.objects.filter(id=account.id))
        account.refresh_from_db()
        assert account.status == "blocked"

    def test_admin_action_deactivate_moodle(self, test_person, admin_user):
        account = UserAccount.objects.create(
            person=test_person,
            service=ServiceType.MOODLE.value,
            account_id="a99999999",
            status="active",
        )
        admin = UserAccountAdmin(UserAccount, AdminSite())
        request = RequestFactory().post("/")
        request.user = admin_user
        admin.message_user = lambda *args, **kwargs: None
        admin.action_deactivate_moodle(
            request, UserAccount.objects.filter(id=account.id)
        )
        account.refresh_from_db()
        assert account.status == "inactive"
