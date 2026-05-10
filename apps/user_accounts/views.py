# By Carlos Dagorret (c) - 2026
"""
File: apps/user_accounts/views.py
Description: DRF views para cuentas externas.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import get_object_or_404, redirect
from rest_framework import generics

from apps.user_accounts.models import UserAccount
from apps.user_accounts.serializers import UserAccountSerializer


class UserAccountListView(generics.ListAPIView):
    """List user accounts."""

    queryset = UserAccount.objects.select_related("person").all()
    serializer_class = UserAccountSerializer


class UserAccountDetailView(generics.RetrieveAPIView):
    """Retrieve a user account by UUID."""

    queryset = UserAccount.objects.select_related("person").all()
    serializer_class = UserAccountSerializer


@staff_member_required
def admin_change_account_status(request, account_id, new_status):
    """Change status from admin action buttons and redirect back to change form."""
    account = get_object_or_404(UserAccount, id=account_id)
    try:
        changed = account.change_status(new_status, user=request.user)
        if changed:
            messages.success(request, f"Status changed to {new_status}")
        else:
            messages.info(request, "Status unchanged")
    except Exception as exc:
        messages.error(request, str(exc))

    return redirect(f"/admin/user_accounts/useraccount/{account.id}/change/")
