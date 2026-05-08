"""User-account API routes."""

from django.urls import path

from apps.user_accounts import views

urlpatterns = [
    path("", views.UserAccountListView.as_view(), name="user-account-list"),
    path("<uuid:pk>/", views.UserAccountDetailView.as_view(), name="user-account-detail"),
]
