# By Carlos Dagorret (c) - 2026
"""
File: apps/user_accounts/urls.py
Description: URLs para user accounts API.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

from django.urls import path

from apps.user_accounts import views

urlpatterns = [
    path(
        "admin/account/<uuid:account_id>/status/<str:new_status>/",
        views.admin_change_account_status,
        name="change-account-status",
    ),
    path("", views.UserAccountListView.as_view(), name="user-account-list"),
    path(
        "<uuid:pk>/",
        views.UserAccountDetailView.as_view(),
        name="user-account-detail",
    ),
]
