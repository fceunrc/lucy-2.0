# By Carlos Dagorret (c) - 2026
"""
File: src/domain/enums.py
Description: Enums centralizados del dominio.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

from enum import StrEnum

from src.domain.exceptions import ValidationError


class PersonType(StrEnum):
    """Supported person categories."""

    STUDENT = "student"
    POSTGRADUATE = "postgraduate"
    CIVILIAN = "civilian"


class PersonStatus(StrEnum):
    """Lifecycle states for a person."""

    ACTIVE = "active"
    SUSPENDED = "suspended"
    DELETED = "deleted"

    def is_terminal(self) -> bool:
        """Return whether this person state is final."""
        return self is PersonStatus.DELETED

    def is_success(self) -> bool:
        """Return whether this person state represents a usable person."""
        return self is PersonStatus.ACTIVE


class ServiceType(StrEnum):
    """External services managed by Lucy."""

    TEAMS = "teams"
    MOODLE = "moodle"
    SIAL = "sial"
    EVELIA = "evelia"


class ActionType(StrEnum):
    """Saga action names for user-account provisioning."""

    CREATE_USER_TEAMS = "create_user_teams"
    CREATE_USER_MOODLE = "create_user_moodle"
    CREATE_USER_EVELIA = "create_user_evelia"


class ActionStatus(StrEnum):
    """Execution states for individual saga actions."""

    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    COMPENSATING = "compensating"
    COMPENSATED = "compensated"

    def is_terminal(self) -> bool:
        """Return whether no further execution is expected for this action."""
        return self in {
            ActionStatus.SUCCESS,
            ActionStatus.FAILED,
            ActionStatus.COMPENSATED,
        }

    def is_success(self) -> bool:
        """Return whether the action completed successfully."""
        return self is ActionStatus.SUCCESS


class SagaStatus(StrEnum):
    """Execution states for a multi-action saga."""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    PARTIALLY_COMPLETED = "partially_completed"
    FAILED = "failed"
    COMPENSATING = "compensating"

    def is_terminal(self) -> bool:
        """Return whether no further saga transitions are expected."""
        return self in {
            SagaStatus.COMPLETED,
            SagaStatus.PARTIALLY_COMPLETED,
            SagaStatus.FAILED,
        }

    def is_success(self) -> bool:
        """Return whether the saga fully completed."""
        return self is SagaStatus.COMPLETED


class UserAccountStatus(StrEnum):
    """Lifecycle states for an external service account."""

    ACTIVE = "active"
    BLOCKED = "blocked"
    SUSPENDED = "suspended"
    INACTIVE = "inactive"
    GRADUATED = "graduated"
    ABANDONED = "abandoned"
    DELETED = "deleted"
    PENDING = "pending"

    def is_terminal(self) -> bool:
        """Return whether this user-account state is final."""
        return self is UserAccountStatus.DELETED

    def is_success(self) -> bool:
        """Return whether this user-account state is usable."""
        return self is UserAccountStatus.ACTIVE


SERVICE_CHOICES = [(service.value, service.name) for service in ServiceType]
USER_ACCOUNT_STATUS_CHOICES = [
    (status.value, status.name) for status in UserAccountStatus
]


class CircuitState(StrEnum):
    """Circuit breaker states."""

    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"

    def is_healthy(self) -> bool:
        """Return whether calls should be allowed through the circuit."""
        return self in {CircuitState.CLOSED, CircuitState.HALF_OPEN}


class DataSource(StrEnum):
    """Sources from which person records can be created."""

    SIAL = "sial"
    FORM = "form"
    API = "api"
    CLI = "cli"
    IMPORT = "import"
    MANUAL = "manual"


class AuditActionType(StrEnum):
    """Audit action names recorded by Lucy."""

    CREATE_PERSON = "create_person"
    UPDATE_PERSON = "update_person"
    DELETE_PERSON = "delete_person"
    SUSPEND_PERSON = "suspend_person"
    REACTIVATE_PERSON = "reactivate_person"
    CREATE_USER_ACCOUNT = "create_user_account"
    UPDATE_USER_ACCOUNT = "update_user_account"
    DELETE_USER_ACCOUNT = "delete_user_account"
    SUSPEND_USER_ACCOUNT = "suspend_user_account"
    CREATE_USER_TEAMS = "create_user_teams"
    CREATE_USER_MOODLE = "create_user_moodle"
    CREATE_USER_EVELIA = "create_user_evelia"
    RUN_SAGA = "run_saga"
    COMPENSATE_SAGA = "compensate_saga"
    HEALTH_CHECK = "health_check"
    ACCOUNT_STATUS_CHANGE = "account.status_change"


class AuditStatus(StrEnum):
    """Outcome states for audit events."""

    SUCCESS = "success"
    ERROR = "error"
    FAILED = "failed"
    WARNING = "warning"
    INFO = "info"

    def is_terminal(self) -> bool:
        """Return whether this audit status captures a finished event."""
        return True

    def is_success(self) -> bool:
        """Return whether this audit status indicates a successful outcome."""
        return self is AuditStatus.SUCCESS


def validate_service(service: ServiceType | str) -> ServiceType:
    """Return a ServiceType from a service enum or raw value."""
    if isinstance(service, ServiceType):
        return service
    try:
        return ServiceType(service)
    except ValueError as exc:
        raise ValidationError(f"Invalid service: {service}") from exc


def validate_action(action: ActionType | str) -> ActionType:
    """Return an ActionType from an action enum or raw value."""
    if isinstance(action, ActionType):
        return action
    try:
        return ActionType(action)
    except ValueError as exc:
        raise ValidationError(f"Invalid action: {action}") from exc
