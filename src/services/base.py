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
from src.domain.exceptions import CircuitBreakerOpen

P = ParamSpec("P")
R = TypeVar("R")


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

    def call(self, func: Callable[P, R], *args: P.args, **kwargs: P.kwargs) -> R:
        """Execute a service call through a CLOSED, OPEN, HALF_OPEN circuit."""
        if self.circuit_state == CircuitState.OPEN:
            can_retry = (
                self.last_failure_time is not None
                and datetime.now() - self.last_failure_time > timedelta(seconds=self.reset_timeout)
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
