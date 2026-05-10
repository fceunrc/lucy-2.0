# By Carlos Dagorret (c) - 2026
"""
File: src/domain/user_account.py
Description: Modelo de dominio UserAccount.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from src.domain.enums import ServiceType, UserAccountStatus
from src.domain.exceptions import ValidationError


@dataclass
class UserAccount:
    """Account created for a person in an external service."""

    id: str
    person_id: str
    service: ServiceType
    account_id: str
    status: UserAccountStatus = UserAccountStatus.ACTIVE
    created_at: Optional[datetime] = None

    def validate(self) -> None:
        """Validate the user-account domain invariants."""
        if not self.id:
            raise ValidationError("UserAccount id is required")
        if not self.person_id:
            raise ValidationError("person_id is required")
        if not isinstance(self.service, ServiceType):
            raise ValidationError("service must be a ServiceType")
        if not self.account_id.strip():
            raise ValidationError("account_id is required")
        if not isinstance(self.status, UserAccountStatus):
            raise ValidationError("status must be a UserAccountStatus")
