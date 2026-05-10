# By Carlos Dagorret (c) - 2026
"""Simulates Moodle REST API (wsfunction-based endpoints)."""

import uuid

from mocks.base_mock import BaseResponse
from mocks.fixtures import VALID_TOKENS, _storage

_INVALID_TOKEN_BODY = {
    "exception": "moodle_exception",
    "errorcode": "invalidtoken",
    "message": "Invalid token - token not found",
}


class MoodleMock:
    """In-memory simulation of the Moodle webservice REST API."""

    def _check_token(self, token: str) -> BaseResponse | None:
        """Return 401 if the token is invalid, else None."""
        if token != VALID_TOKENS["moodle"]:
            return BaseResponse(401, _INVALID_TOKEN_BODY)
        return None

    def create_users(self, users: list[dict], token: str) -> BaseResponse:
        """POST wsfunction=core_user_create_users — 401 bad token, 400 duplicate username."""
        if err := self._check_token(token):
            return err
        result = []
        for user in users:
            username = user.get("username", "")
            if username in _storage["moodle_by_username"]:
                return BaseResponse(
                    400,
                    {
                        "exception": "invalid_parameter_exception",
                        "errorcode": "invalidparameter",
                        "message": f"Username already exists: {username}",
                    },
                )
            raw_id = str(uuid.uuid4()).replace("-", "")[:8]
            numeric_id = int(raw_id, 16) % 100_000 + 1
            user_record = {
                "id": raw_id,
                "numeric_id": numeric_id,
                "username": username,
                "firstname": user.get("firstname", ""),
                "lastname": user.get("lastname", ""),
                "email": user.get("email", ""),
                "auth": user.get("auth", "manual"),
                "confirmed": 1,
                "suspended": 0,
                "enrolledcourses": [],
            }
            _storage["moodle_users"][raw_id] = user_record
            _storage["moodle_by_username"][username] = raw_id
            result.append({"id": numeric_id, "username": username})
        return BaseResponse(200, result)

    def enrol_users(self, enrollments: list[dict], token: str) -> BaseResponse:
        """POST wsfunction=core_enrol_enrol_users — 401 bad token, null body on success."""
        if err := self._check_token(token):
            return err
        _storage["moodle_enrollments"].extend(enrollments)
        return BaseResponse(200, None)

    def get_users_by_field(
        self, field: str, values: list[str], token: str
    ) -> BaseResponse:
        """GET wsfunction=core_user_get_users_by_field — 401 bad token, list on success."""
        if err := self._check_token(token):
            return err
        matched = [
            u
            for u in _storage["moodle_users"].values()
            if str(u.get(field, "")) in values
        ]
        return BaseResponse(200, matched)

    def get_enrolled_users(self, token: str, course_id: int) -> BaseResponse:
        """GET wsfunction=core_enrol_get_enrolled_users — users enrolled in a given course."""
        if err := self._check_token(token):
            return err
        enrolled_ids = {
            e["userid"]
            for e in _storage["moodle_enrollments"]
            if e.get("courseid") == course_id
        }
        result = []
        for user in _storage["moodle_users"].values():
            if user["id"] in enrolled_ids or user["numeric_id"] in enrolled_ids:
                result.append(user)
        return BaseResponse(200, result)
