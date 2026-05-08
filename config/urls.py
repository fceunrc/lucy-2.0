"""
File: config/urls.py
Description: Django URL routing del proyecto.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path


def root_view(request):
    return JsonResponse(
        {
            "name": "LUCY 2.0",
            "status": "running",
            "endpoints": {
                "admin": "/admin/",
                "dashboard": "/dashboard/",
                "persons": "/api/v1/persons/",
                "accounts": "/api/v1/accounts/",
            },
        }
    )


urlpatterns = [
    path("", root_view, name="root"),
    path("admin/", admin.site.urls),
    path("dashboard/", include("apps.dashboard.urls")),
    path("api/v1/persons/", include("apps.persons.urls")),
    path("api/v1/accounts/", include("apps.user_accounts.urls")),
]
