"""
File: apps/user_accounts/admin.py
Description: Django admin para UserAccount.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

from django.contrib import admin

from apps.user_accounts.models import UserAccount


@admin.register(UserAccount)
class UserAccountAdmin(admin.ModelAdmin):
    """Admin registration for user accounts."""

    list_display = ["person", "service", "account_id", "status", "created_at"]
    list_filter = ["service", "status", "created_at"]
    search_fields = ["person__dni", "person__nombre", "account_id"]
    readonly_fields = ["id", "created_at", "updated_at"]
