# By Carlos Dagorret (c) - 2026
"""
File: apps/persons/urls.py
Description: URLs para persons API.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

from django.urls import path

from apps.persons import views

urlpatterns = [
    path("", views.PersonListCreateView.as_view(), name="person-list"),
    path("<uuid:pk>/", views.PersonDetailView.as_view(), name="person-detail"),
]
