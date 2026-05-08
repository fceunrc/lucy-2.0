"""Simulates Microsoft Graph API for user management and license assignment."""

import uuid
from datetime import datetime, timezone

from mocks.base_mock import BaseResponse
from mocks.fixtures import _storage

_NOT_FOUND_BODY = {
    "error": {
        "code": "Request_ResourceNotFound",
        "message": "Resource does not exist or one of its queried reference-property objects are not present.",
    }
}


class TeamsMock:
    """In-memory simulation of the Microsoft Graph API user endpoints."""

    def create_user(
        self,
        user_principal_name: str,
        display_name: str,
        mail_nickname: str,
        password_profile: dict,
    ) -> BaseResponse:
        """POST /v1.0/users — creates a user; 400 if userPrincipalName is duplicate."""
        if user_principal_name in _storage["teams_by_upn"]:
            return BaseResponse(
                400,
                {
                    "error": {
                        "code": "Request_BadRequest",
                        "message": "Another object with the same value for property userPrincipalName already exists.",
                    }
                },
            )
        user_id = str(uuid.uuid4())
        user = {
            "id": user_id,
            "userPrincipalName": user_principal_name,
            "displayName": display_name,
            "mailNickname": mail_nickname,
            "accountEnabled": True,
            "assignedLicenses": [],
            "createdDateTime": datetime.now(timezone.utc).isoformat(),
        }
        _storage["teams"][user_id] = user
        _storage["teams_by_upn"][user_principal_name] = user_id
        return BaseResponse(
            201,
            {
                "id": user_id,
                "userPrincipalName": user_principal_name,
                "displayName": display_name,
                "createdDateTime": user["createdDateTime"],
            },
        )

    def get_user(self, user_id: str) -> BaseResponse:
        """GET /v1.0/users/{id} — returns the full user; 404 if not found."""
        user = _storage["teams"].get(user_id)
        if not user:
            return BaseResponse(404, _NOT_FOUND_BODY)
        return BaseResponse(200, user)

    def update_user(self, user_id: str, **kwargs: object) -> BaseResponse:
        """PATCH /v1.0/users/{id} — updates allowed fields; 404 if not found."""
        user = _storage["teams"].get(user_id)
        if not user:
            return BaseResponse(404, _NOT_FOUND_BODY)
        allowed = {"displayName", "jobTitle", "mobilePhone", "department", "accountEnabled"}
        for key, value in kwargs.items():
            if key in allowed:
                user[key] = value
        return BaseResponse(204, {})

    def assign_license(
        self,
        user_id: str,
        sku_id: str,
        disabled_plans: list | None = None,
    ) -> BaseResponse:
        """POST /v1.0/users/{id}/assignLicense — appends a license; 404 if not found."""
        user = _storage["teams"].get(user_id)
        if not user:
            return BaseResponse(404, _NOT_FOUND_BODY)
        user["assignedLicenses"].append(
            {"skuId": sku_id, "disabledPlans": disabled_plans or []}
        )
        return BaseResponse(200, user)
