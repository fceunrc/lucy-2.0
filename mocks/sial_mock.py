"""Simulates SIAL (UTI) REST API for aspirante management."""

from datetime import datetime, timezone

from mocks.base_mock import BaseResponse
from mocks.fixtures import _storage


class SialMock:
    """In-memory simulation of the SIAL aspirantes REST API."""

    def get_aspirante(self, dni: str) -> BaseResponse:
        """GET /api/aspirantes/{dni} — returns aspirante; 404 if not found."""
        aspirante = _storage["sial"].get(dni)
        if not aspirante:
            return BaseResponse(404, {"error": "Aspirante not found", "dni": dni})
        return BaseResponse(200, aspirante)

    def create_aspirante(self, data: dict) -> BaseResponse:
        """POST /api/aspirantes — creates aspirante; 400 if DNI missing or duplicate."""
        dni = data.get("dni", "").strip()
        if not dni:
            return BaseResponse(400, {"error": "DNI is required"})
        if dni in _storage["sial"]:
            return BaseResponse(400, {"error": "Aspirante already exists", "dni": dni})
        aspirante = {
            **data,
            "estado": data.get("estado", "activo"),
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        _storage["sial"][dni] = aspirante
        return BaseResponse(201, aspirante)

    def update_aspirante(self, dni: str, data: dict) -> BaseResponse:
        """PUT /api/aspirantes/{dni} — updates existing aspirante; 404 if not found."""
        if dni not in _storage["sial"]:
            return BaseResponse(404, {"error": "Aspirante not found", "dni": dni})
        updates = {k: v for k, v in data.items() if k != "dni"}
        _storage["sial"][dni].update(updates)
        _storage["sial"][dni]["updated_at"] = datetime.now(timezone.utc).isoformat()
        return BaseResponse(200, _storage["sial"][dni])

    def list_aspirantes(self, estado: str | None = None) -> BaseResponse:
        """GET /api/aspirantes?estado=activo — lists all aspirantes, optionally filtered."""
        aspirantes = list(_storage["sial"].values())
        if estado:
            aspirantes = [a for a in aspirantes if a.get("estado") == estado]
        return BaseResponse(200, {"count": len(aspirantes), "results": aspirantes})
