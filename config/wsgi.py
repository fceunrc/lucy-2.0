# By Carlos Dagorret (c) - 2026
"""
File: config/wsgi.py
Description: WSGI entry point para producción.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

application = get_wsgi_application()
