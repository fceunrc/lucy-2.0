# By Carlos Dagorret (c) - 2026
"""Initialize default SystemConfig rows for Teams and Moodle."""

from django.core.management.base import BaseCommand

from apps.dashboard.models import SystemConfig


class Command(BaseCommand):
    help = "Create default SystemConfig rows for teams and moodle."

    def handle(self, *args, **options):
        defaults = [
            {
                "service": SystemConfig.SERVICE_TEAMS,
                "prefix": "a",
                "variable": SystemConfig.VARIABLE_DNI,
                "suffix": "@eco.unrc.edu.ar",
                "domain": "eco.unrc.edu.ar",
            },
            {
                "service": SystemConfig.SERVICE_MOODLE,
                "prefix": "a",
                "variable": SystemConfig.VARIABLE_DNI,
                "suffix": "",
                "domain": "",
            },
        ]

        for row in defaults:
            config, created = SystemConfig.objects.update_or_create(
                service=row["service"],
                defaults=row,
            )
            status = "created" if created else "updated"
            self.stdout.write(f"{config.service}: {status}")
