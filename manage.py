#!/usr/bin/env python
# By Carlos Dagorret (c) - 2026
"""
File: manage.py
Description: Django management script.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

import os
import sys


def main() -> None:
    """Run Django administrative commands."""
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    from django.core.management import execute_from_command_line

    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
