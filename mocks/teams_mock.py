# By Carlos Dagorret (c) - 2026
"""Simulates Microsoft Graph API for user management and license assignment."""

import uuid
from datetime import datetime, timezone

from mocks.base_mock import BaseResponse
from mocks.fixtures import VALID_TOKENS, _storage

_NOT_FOUND_BODY = {
    "error": {
        "code": "Request_ResourceNotFound",
        "message": "Resource does not exist or one of its queried reference-property objects are not present.",
    }
}

_UNAUTHORIZED_BODY = {
    "error": {
        "code": "InvalidAuthenticationToken",
        "message": "CompactToken parsing failed with error code: 80049217",
    }
}


def _auth_error(token: str) -> BaseResponse | None:
    """Return 401 if token is invalid, else None."""
    if token != VALID_TOKENS["teams"]:
        return BaseResponse(401, _UNAUTHORIZED_BODY)
    return None


class TeamsMock:
    """In-memory simulation of the Microsoft Graph API user endpoints."""

    def create_user(
        self,
        token: str,
        user_principal_name: str,
        display_name: str,
        mail_nickname: str,
        password_profile: dict,
    ) -> BaseResponse:
        """POST /v1.0/users — 401 bad token, 400 duplicate UPN, 201 on success."""
        if err := _auth_error(token):
            return err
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

    def get_user(self, token: str, user_id: str) -> BaseResponse:
        """GET /v1.0/users/{id} — 401 bad token, 404 not found, 200 on success."""
        if err := _auth_error(token):
            return err
        user = _storage["teams"].get(user_id)
        if not user:
            return BaseResponse(404, _NOT_FOUND_BODY)
        return BaseResponse(200, user)

    def update_user(self, token: str, user_id: str, **kwargs: object) -> BaseResponse:
        """PATCH /v1.0/users/{id} — 401 bad token, 404 not found, 204 on success."""
        if err := _auth_error(token):
            return err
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
        token: str,
        user_id: str,
        sku_id: str,
        disabled_plans: list | None = None,
    ) -> BaseResponse:
        """POST /v1.0/users/{id}/assignLicense — 401 bad token, 404 not found, 200 on success."""
        if err := _auth_error(token):
            return err
        user = _storage["teams"].get(user_id)
        if not user:
            return BaseResponse(404, _NOT_FOUND_BODY)
        user["assignedLicenses"].append(
            {"skuId": sku_id, "disabledPlans": disabled_plans or []}
        )
        return BaseResponse(200, user)

    def get_users_batch(self, token: str, users_list: list[str]) -> BaseResponse:
        """
        POST /v1.0/users/batch — resolve a list of UPNs or user IDs to full user objects.
        Returns {"value": [...], "count": N}. Unknown identifiers are silently skipped.
        """
        if err := _auth_error(token):
            return err
        result = []
        for identifier in users_list:
            user = _storage["teams"].get(identifier)
            if not user:
                uid = _storage["teams_by_upn"].get(identifier)
                if uid:
                    user = _storage["teams"].get(uid)
            if user:
                result.append(user)
        return BaseResponse(200, {"value": result, "count": len(result)})
