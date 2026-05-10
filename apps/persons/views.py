# By Carlos Dagorret (c) - 2026
"""
File: apps/persons/views.py
Description: DRF views para CRUD de personas.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

from rest_framework import generics

from apps.persons.models import Person
from apps.persons.serializers import PersonSerializer


class PersonListCreateView(generics.ListCreateAPIView):
    """List existing persons or create a new person."""

    queryset = Person.objects.all()
    serializer_class = PersonSerializer


class PersonDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a person by UUID."""

    queryset = Person.objects.all()
    serializer_class = PersonSerializer
