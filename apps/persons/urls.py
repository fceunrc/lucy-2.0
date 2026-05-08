"""Person API routes."""

from django.urls import path

from apps.persons import views

urlpatterns = [
    path("", views.PersonListCreateView.as_view(), name="person-list"),
    path("<uuid:pk>/", views.PersonDetailView.as_view(), name="person-detail"),
]
