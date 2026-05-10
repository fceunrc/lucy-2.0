# By Carlos Dagorret (c) - 2026
"""
File: src/domain/saga.py
Description: Entidades de dominio para SAGA pattern.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional

from src.domain.enums import (
    ActionStatus,
    ActionType,
    SagaStatus,
    validate_action,
)


@dataclass
class ActionState:
    """State for a single saga action."""

    action_type: ActionType
    status: ActionStatus = ActionStatus.PENDING
    result: Optional[Dict[str, object]] = None
    error: Optional[str] = None

    def is_success(self) -> bool:
        """Return whether this action completed successfully."""
        return self.status.is_success()


@dataclass
class SagaStateData:
    """Serializable state for a saga execution."""

    saga_id: str
    person_id: str
    saga_state: SagaStatus = SagaStatus.PENDING
    actions: Dict[ActionType, ActionState] = field(default_factory=dict)

    def add_action(self, action_type: ActionType | str) -> ActionState:
        """Add an action to the saga when it is not already present."""
        normalized_action = validate_action(action_type)
        if normalized_action not in self.actions:
            self.actions[normalized_action] = ActionState(
                action_type=normalized_action
            )
        return self.actions[normalized_action]

    def mark_action_success(
        self,
        action_type: ActionType | str,
        result: Optional[Dict[str, object]] = None,
    ) -> None:
        """Mark an action as successfully completed."""
        action = self.add_action(action_type)
        action.status = ActionStatus.SUCCESS
        action.result = result
        action.error = None
        if self.actions and all(
            item.status is ActionStatus.SUCCESS
            for item in self.actions.values()
        ):
            self.saga_state = SagaStatus.COMPLETED
        else:
            self.saga_state = SagaStatus.RUNNING

    def mark_action_failed(
        self, action_type: ActionType | str, error: str
    ) -> None:
        """Mark an action as failed and update the saga outcome."""
        action = self.add_action(action_type)
        action.status = ActionStatus.FAILED
        action.error = error
        if any(
            item.status is ActionStatus.SUCCESS
            for item in self.actions.values()
        ):
            self.saga_state = SagaStatus.PARTIALLY_COMPLETED
        else:
            self.saga_state = SagaStatus.FAILED

    def get_failed_actions(self) -> List[ActionState]:
        """Return all failed actions in insertion order."""
        return [
            action
            for action in self.actions.values()
            if action.status is ActionStatus.FAILED
        ]

    def should_compensate(self) -> bool:
        """Return whether completed actions need compensation."""
        has_success = any(
            action.status is ActionStatus.SUCCESS
            for action in self.actions.values()
        )
        has_failure = any(
            action.status is ActionStatus.FAILED
            for action in self.actions.values()
        )
        return has_success and has_failure
