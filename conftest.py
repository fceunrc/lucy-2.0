# By Carlos Dagorret (c) - 2026
"""
File: conftest.py
Description: Pytest configuration para Django.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

import os

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()
