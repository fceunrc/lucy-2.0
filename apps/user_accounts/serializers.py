# By Carlos Dagorret (c) - 2026
"""
File: apps/user_accounts/serializers.py
Description: DRF serializer para UserAccount.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

from rest_framework import serializers

from apps.user_accounts.models import UserAccount
from src.domain.enums import ServiceType, UserAccountStatus


class UserAccountSerializer(serializers.ModelSerializer):
    """Serialize user-account records."""

    service = serializers.ChoiceField(
        choices=[(service.value, service.name) for service in ServiceType]
    )
    status = serializers.ChoiceField(
        choices=[(status.value, status.name) for status in UserAccountStatus]
    )

    class Meta:
        """Serializer metadata for user accounts."""

        model = UserAccount
        fields = [
            "id",
            "person",
            "service",
            "account_id",
            "status",
            "created_at",
        ]
        read_only_fields = ["id", "person", "created_at"]
