# By Carlos Dagorret (c) - 2026
"""
File: src/services/base.py
Description: BaseService con circuit breaker.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

from collections.abc import Callable
from datetime import datetime, timedelta
from typing import ParamSpec, TypeVar

from src.domain.enums import CircuitState
from src.domain.exceptions import CircuitBreakerOpen, ServiceNotAvailable

P = ParamSpec("P")
R = TypeVar("R")
PLACEHOLDER_VALUES = {
    "your-token",
    "your-token-here",
    "https://your-moodle",
    "https://your-moodle.edu.ar",
}


class BaseService:
    """Base class for external service clients with circuit breaker support."""

    def __init__(
        self,
        name: str,
        failure_threshold: int = 5,
        reset_timeout: int = 60,
        request_timeout: int = 5,
    ) -> None:
        """Initialize service metadata and circuit breaker state."""
        self.name = name
        self.failure_threshold = failure_threshold
        self.reset_timeout = reset_timeout
        self.request_timeout = request_timeout
        self.circuit_state = CircuitState.CLOSED
        self.failure_count = 0
        self.last_failure_time: datetime | None = None

    def call(
        self, func: Callable[P, R], *args: P.args, **kwargs: P.kwargs
    ) -> R:
        """Execute a service call through a CLOSED, OPEN, HALF_OPEN circuit."""
        if self.circuit_state == CircuitState.OPEN:
            can_retry = (
                self.last_failure_time is not None
                and datetime.now() - self.last_failure_time
                > timedelta(seconds=self.reset_timeout)
            )
            if can_retry:
                self.circuit_state = CircuitState.HALF_OPEN
            else:
                raise CircuitBreakerOpen()

        try:
            result = func(*args, **kwargs)
            if self.circuit_state == CircuitState.HALF_OPEN:
                self.circuit_state = CircuitState.CLOSED
                self.failure_count = 0
            return result
        except Exception:
            self.failure_count += 1
            self.last_failure_time = datetime.now()
            if self.failure_count >= self.failure_threshold:
                self.circuit_state = CircuitState.OPEN
            raise

    def require_config(self, key: str, value: str | None) -> str:
        """Return a non-placeholder config value or raise a service error."""
        normalized = (value or "").strip()
        if not normalized or normalized in PLACEHOLDER_VALUES:
            raise ServiceNotAvailable(f"{key} not configured in .env")
        return normalized

    def require_url(self, key: str, value: str | None) -> str:
        """Return a valid HTTP URL config value or raise a service error."""
        normalized = self.require_config(key, value)
        if not normalized.startswith(("http://", "https://")):
            raise ServiceNotAvailable(f"{key} must be a valid URL")
        return normalized
