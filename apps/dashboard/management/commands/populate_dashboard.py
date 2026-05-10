# By Carlos Dagorret (c) - 2026
"""Management command: populate the dashboard with 100 test persons."""

from django.core.management.base import BaseCommand

from apps.dashboard.fixtures import generate_dashboard_fixtures


class Command(BaseCommand):
    help = "Create 100 fixture persons (DNI 70000001-70000100) with accounts and audit logs."

    def handle(self, *args, **options):
        self.stdout.write("Generating dashboard fixtures…")
        result = generate_dashboard_fixtures()
        self.stdout.write(
            self.style.SUCCESS(
                f"Created {result['persons']} persons, "
                f"{result['accounts']} accounts, "
                f"{result['audit_logs']} audit logs"
            )
        )
