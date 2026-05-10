# By Carlos Dagorret (c) - 2026
import json
from pathlib import Path

from django.conf import settings
from django.views.generic import TemplateView


class DashboardView(TemplateView):
    template_name = "dashboard/index.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(self._vite_assets())
        return context

    def _vite_assets(self):
        primary_manifest = (
            Path(settings.BASE_DIR)
            / "apps"
            / "dashboard"
            / "static"
            / "dashboard"
            / ".vite"
            / "manifest.json"
        )
        fallback_manifest = (
            Path(settings.BASE_DIR) / "frontend" / "dist" / ".vite" / "manifest.json"
        )

        if primary_manifest.exists():
            manifest_path = primary_manifest
            static_prefix = "dashboard/"
        elif fallback_manifest.exists():
            manifest_path = fallback_manifest
            static_prefix = ""
        else:
            return {"vite_entry_js": "", "vite_entry_css": []}

        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return {"vite_entry_js": "", "vite_entry_css": []}

        entry = manifest.get("src/main.js") or manifest.get("index.html") or {}
        js_file = entry.get("file", "")
        css_files = entry.get("css", [])
        return {
            "vite_entry_js": f"{settings.STATIC_URL}{static_prefix}{js_file}" if js_file else "",
            "vite_entry_css": [
                f"{settings.STATIC_URL}{static_prefix}{css}" for css in css_files
            ],
        }
