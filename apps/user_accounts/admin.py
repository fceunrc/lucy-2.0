# By Carlos Dagorret (c) - 2026
"""
File: apps/user_accounts/admin.py
Description: Django admin para UserAccount.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from apps.user_accounts.models import UserAccount


@admin.register(UserAccount)
class UserAccountAdmin(admin.ModelAdmin):
    """Admin registration for user accounts."""

    list_display = ("person_dni", "service", "account_id", "status_badge", "created_at")
    list_filter = ("service", "status", "created_at")
    search_fields = ("person__dni", "person__nombre", "account_id")
    readonly_fields = ("id", "created_at", "updated_at", "status_actions")
    actions = (
        "action_block_teams",
        "action_unblock_teams",
        "action_suspend_teams",
        "action_deactivate_moodle",
        "action_activate_moodle",
    )

    def person_dni(self, obj):
        return obj.person.dni

    person_dni.short_description = "DNI"

    def status_badge(self, obj):
        colors = {
            "active": "green",
            "blocked": "red",
            "suspended": "orange",
            "inactive": "gray",
            "graduated": "blue",
            "abandoned": "darkred",
        }
        color = colors.get(obj.status, "gray")
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display(),
        )

    status_badge.short_description = "Status"

    def status_actions(self, obj):
        if not obj:
            return "-"

        buttons = []

        def add_button(new_status, label, color):
            url = reverse(
                "change-account-status",
                kwargs={"account_id": obj.id, "new_status": new_status},
            )
            buttons.append(
                format_html(
                    '<a class="button" href="{}" style="margin-right:6px;background:{};color:#fff;border-color:{};">{}</a>',
                    url,
                    color,
                    color,
                    label,
                )
            )

        if obj.service == "teams":
            if obj.status == "active":
                add_button("blocked", "🔒 Block", "#dc3545")
                add_button("suspended", "⏸️ Suspend", "#f59e0b")
            elif obj.status in {"blocked", "suspended"}:
                add_button("active", "🔓 Unblock", "#28a745")

        elif obj.service == "moodle":
            if obj.status == "active":
                add_button("inactive", "❌ Deactivate", "#f59e0b")
            elif obj.status == "inactive":
                add_button("active", "✅ Activate", "#28a745")

        elif obj.service == "sial":
            if obj.status == "active":
                add_button("graduated", "🎓 Graduated", "#0d6efd")
                add_button("abandoned", "❌ Abandoned", "#8b0000")
            elif obj.status in {"graduated", "abandoned"}:
                add_button("active", "🔄 Reactivate", "#28a745")

        if not buttons:
            return "-"

        return format_html("".join(str(button) for button in buttons))

    status_actions.short_description = "Status actions"

    @admin.action(description="Block in Teams")
    def action_block_teams(self, request, queryset):
        accounts = queryset.filter(service="teams")
        changed = 0
        for account in accounts:
            changed += int(account.change_status("blocked", user=request.user))
        self.message_user(request, f"{changed} Teams accounts blocked")

    @admin.action(description="Unblock in Teams")
    def action_unblock_teams(self, request, queryset):
        accounts = queryset.filter(service="teams")
        changed = 0
        for account in accounts:
            changed += int(account.change_status("active", user=request.user))
        self.message_user(request, f"{changed} Teams accounts unblocked")

    @admin.action(description="Suspend in Teams")
    def action_suspend_teams(self, request, queryset):
        accounts = queryset.filter(service="teams")
        changed = 0
        for account in accounts:
            changed += int(account.change_status("suspended", user=request.user))
        self.message_user(request, f"{changed} Teams accounts suspended")

    @admin.action(description="Deactivate in Moodle")
    def action_deactivate_moodle(self, request, queryset):
        accounts = queryset.filter(service="moodle")
        changed = 0
        for account in accounts:
            changed += int(account.change_status("inactive", user=request.user))
        self.message_user(request, f"{changed} Moodle accounts deactivated")

    @admin.action(description="Activate in Moodle")
    def action_activate_moodle(self, request, queryset):
        accounts = queryset.filter(service="moodle")
        changed = 0
        for account in accounts:
            changed += int(account.change_status("active", user=request.user))
        self.message_user(request, f"{changed} Moodle accounts activated")
