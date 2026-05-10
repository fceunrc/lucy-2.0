# By Carlos Dagorret (c) - 2026
"""
File: apps/persons/serializers.py
Description: DRF serializer para Person.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

from rest_framework import serializers

from apps.persons.models import Person
from src.domain.enums import PersonType


class PersonSerializer(serializers.ModelSerializer):
    """Serialize person records."""

    person_type = serializers.ChoiceField(
        choices=[
            (person_type.value, person_type.name) for person_type in PersonType
        ]
    )
    status = serializers.CharField(read_only=True)

    class Meta:
        """Serializer metadata for persons."""

        model = Person
        fields = [
            "id",
            "dni",
            "nombre",
            "email_personal",
            "person_type",
            "status",
            "source",
            "created_at",
        ]
        read_only_fields = ["id", "status", "source", "created_at"]
