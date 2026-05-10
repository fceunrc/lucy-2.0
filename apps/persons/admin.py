# By Carlos Dagorret (c) - 2026
"""
File: apps/persons/admin.py
Description: Django admin para Person.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

from django.contrib import admin

from apps.persons.models import Person


@admin.register(Person)
class PersonAdmin(admin.ModelAdmin):
    """Admin registration for persons."""

    list_display = ["dni", "nombre", "person_type", "status", "created_at"]
    list_filter = ["person_type", "status", "created_at"]
    search_fields = ["dni", "nombre", "email_personal"]
    readonly_fields = ["id", "created_at", "updated_at"]
