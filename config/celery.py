"""Celery application configuration for Lucy 2.0."""

import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("lucy")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.conf.imports = ("apps.tasks.actions",)
app.autodiscover_tasks()
