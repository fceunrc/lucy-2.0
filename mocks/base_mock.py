# By Carlos Dagorret (c) - 2026
"""Base HTTP response simulation classes for mock services."""

import json


class BaseResponse:
    """Simulates an HTTP response returned by an external service."""

    def __init__(
        self,
        status_code: int,
        data: dict | list | None = None,
        headers: dict | None = None,
    ) -> None:
        self.status_code = status_code
        self.headers = {"Content-Type": "application/json", **(headers or {})}
        self._data = data

    def json(self) -> dict | list | None:
        return self._data

    @property
    def text(self) -> str:
        return json.dumps(self._data)

    @property
    def ok(self) -> bool:
        return self.status_code < 400


class MockError(Exception):
    """Raised when a mock service encounters an unrecoverable error."""

    def __init__(self, message: str, status_code: int = 500) -> None:
        super().__init__(message)
        self.status_code = status_code
