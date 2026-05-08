"""
File: apps/user_accounts/urls.py
Description: URLs para user accounts API.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

from django.urls import path

from apps.user_accounts import views

urlpatterns = [
    path("", views.UserAccountListView.as_view(), name="user-account-list"),
    path(
        "<uuid:pk>/",
        views.UserAccountDetailView.as_view(),
        name="user-account-detail",
    ),
]
