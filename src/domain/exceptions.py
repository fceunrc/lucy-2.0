# By Carlos Dagorret (c) - 2026
"""
File: src/domain/exceptions.py
Description: Excepciones de dominio de LUCY.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""


class DomainError(Exception):
    """Base class for all Lucy domain errors."""


class InvalidDNI(DomainError):
    """Raised when a DNI does not satisfy domain validation rules."""


class InvalidEmail(DomainError):
    """Raised when an email address is invalid."""


class PersonNotFound(DomainError):
    """Raised when a person cannot be found in the selected repository."""


class ServiceNotAvailable(DomainError):
    """Raised when an external service cannot complete an operation."""


class CircuitBreakerOpen(ServiceNotAvailable):
    """Raised when a service call is blocked by an open circuit breaker."""


class ValidationError(DomainError):
    """Raised when a domain object is internally inconsistent."""
