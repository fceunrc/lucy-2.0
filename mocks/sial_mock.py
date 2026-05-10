# By Carlos Dagorret (c) - 2026
"""Simulates SIAL (UTI) REST API for aspirante management."""

from datetime import datetime, timezone

from mocks.base_mock import BaseResponse
from mocks.fixtures import VALID_TOKENS, _storage

_UNAUTHORIZED_BODY = {"error": "Unauthorized", "message": "Invalid or missing API key"}


def _auth_error(token: str) -> BaseResponse | None:
    """Return 401 if token is invalid, else None."""
    if token != VALID_TOKENS["sial"]:
        return BaseResponse(401, _UNAUTHORIZED_BODY)
    return None


class SialMock:
    """In-memory simulation of the SIAL aspirantes REST API."""

    def get_aspirante(self, token: str, dni: str) -> BaseResponse:
        """GET /api/aspirantes/{dni} — 401 bad token, 404 not found, 200 on success."""
        if err := _auth_error(token):
            return err
        aspirante = _storage["sial"].get(dni)
        if not aspirante:
            return BaseResponse(404, {"error": "Aspirante not found", "dni": dni})
        return BaseResponse(200, aspirante)

    def create_aspirante(self, token: str, data: dict) -> BaseResponse:
        """POST /api/aspirantes — 401 bad token, 400 missing/duplicate DNI, 201 on success."""
        if err := _auth_error(token):
            return err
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

    def update_aspirante(self, token: str, dni: str, data: dict) -> BaseResponse:
        """PUT /api/aspirantes/{dni} — 401 bad token, 404 not found, 200 on success."""
        if err := _auth_error(token):
            return err
        if dni not in _storage["sial"]:
            return BaseResponse(404, {"error": "Aspirante not found", "dni": dni})
        updates = {k: v for k, v in data.items() if k != "dni"}
        _storage["sial"][dni].update(updates)
        _storage["sial"][dni]["updated_at"] = datetime.now(timezone.utc).isoformat()
        return BaseResponse(200, _storage["sial"][dni])

    def list_aspirantes(self, token: str, estado: str | None = None) -> BaseResponse:
        """GET /api/aspirantes?estado=activo — 401 bad token, list on success."""
        if err := _auth_error(token):
            return err
        aspirantes = list(_storage["sial"].values())
        if estado:
            aspirantes = [a for a in aspirantes if a.get("estado") == estado]
        return BaseResponse(200, {"count": len(aspirantes), "results": aspirantes})
