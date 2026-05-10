# By Carlos Dagorret (c) - 2026
"""
File: src/cli/commands/health.py
Description: CLI health check para PostgreSQL, Redis y Celery.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

from __future__ import annotations

import os
from collections.abc import Callable

import click

from src.cli.outputs import print_health

HealthEntry = dict[str, bool | str]
HealthReport = dict[str, HealthEntry]


@click.group(name="health")
def health_group() -> None:
    """Run health-check commands."""


@health_group.command(name="status")
def status() -> None:
    """Check PostgreSQL, Redis, and Celery health."""
    _ensure_django()
    report: HealthReport = {
        "PostgreSQL": _run_check(_check_postgresql),
        "Redis": _run_check(_check_redis),
        "Celery": _run_check(_check_celery),
    }
    print_health(report)


def _ensure_django() -> None:
    """Initialize Django if this command module is used outside main.py."""
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

    import django
    from django.apps import apps

    if not apps.ready:
        django.setup()


def _run_check(check: Callable[[], str]) -> HealthEntry:
    """Execute one health check and normalize its result."""
    try:
        details = check()
    except Exception as exc:
        return {"ok": False, "details": str(exc)}
    return {"ok": True, "details": details}


def _check_postgresql() -> str:
    """Return PostgreSQL health details after a simple query succeeds."""
    from django.db import connections

    connection = connections["default"]
    connection.ensure_connection()
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        cursor.fetchone()
    return "Connected"


def _check_redis() -> str:
    """Return Redis health details after a ping succeeds."""
    import redis
    from django.conf import settings

    client = redis.from_url(settings.CELERY_BROKER_URL)
    client.ping()
    return "Ping successful"


def _check_celery() -> str:
    """Return Celery health details after the app loads."""
    from config.celery import app

    app.loader.import_default_modules()
    if not app.main:
        raise RuntimeError("Celery app has no name")
    return "App loaded"
