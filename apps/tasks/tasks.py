# By Carlos Dagorret (c) - 2026
"""Celery autodiscovery bridge for task actions."""

from apps.tasks.actions import (
    create_user_evelia,
    create_user_moodle,
    create_user_teams,
)

__all__ = (
    "create_user_evelia",
    "create_user_moodle",
    "create_user_teams",
)
