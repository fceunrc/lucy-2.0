"""Shared in-memory storage, fake data generators, and seed helpers."""

import random
from datetime import datetime, timezone

_storage: dict = {
    "teams": {},               # user_id -> user dict
    "teams_by_upn": {},        # userPrincipalName -> user_id
    "moodle_users": {},        # moodle_id -> user dict
    "moodle_by_username": {},  # username -> moodle_id
    "moodle_enrollments": [],  # list of enrollment dicts
    "sial": {},                # dni -> aspirante dict
}

VALID_TOKENS = {
    "teams": "mock-teams-token-abc123",
    "moodle": "mock-moodle-token-xyz789",
    "sial": "mock-sial-token-def456",
}

MOCK_COURSES = [
    {"id": 1, "shortname": "CS101", "fullname": "Introducción a la Informática"},
    {"id": 2, "shortname": "MAT201", "fullname": "Matemática Discreta"},
    {"id": 3, "shortname": "POO301", "fullname": "Programación Orientada a Objetos"},
]

_FIRST_NAMES = ["Juan", "María", "Carlos", "Ana", "Luis", "Laura", "Pedro", "Sofía"]
_LAST_NAMES = ["García", "López", "Martínez", "González", "Rodríguez", "Fernández"]


def generate_dni() -> str:
    """Return a random 8-digit DNI string."""
    return str(random.randint(10_000_000, 99_999_999))


def generate_aspirante(dni: str | None = None) -> dict:
    """Return a fake aspirante dict with realistic field values."""
    dni = dni or generate_dni()
    nombre = random.choice(_FIRST_NAMES)
    apellido = random.choice(_LAST_NAMES)
    suffix = dni[-4:]
    return {
        "dni": dni,
        "nombre": nombre,
        "apellido": apellido,
        "nombre_completo": f"{nombre} {apellido}",
        "email": f"{nombre.lower()}.{apellido.lower()}{suffix}@ejemplo.edu.ar",
        "estado": "activo",
        "tipo": "estudiante",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }


def generate_aspirantes(n: int = 5) -> list[dict]:
    """Return n fake aspirante dicts with unique DNIs."""
    used: set[str] = set()
    result = []
    while len(result) < n:
        dni = generate_dni()
        if dni not in used:
            used.add(dni)
            result.append(generate_aspirante(dni))
    return result


def reset_storage() -> None:
    """Clear all in-memory mock stores."""
    _storage["teams"].clear()
    _storage["teams_by_upn"].clear()
    _storage["moodle_users"].clear()
    _storage["moodle_by_username"].clear()
    _storage["moodle_enrollments"].clear()
    _storage["sial"].clear()


def seed_sial(aspirantes: list[dict] | None = None) -> None:
    """Populate the SIAL store with test data (10 aspirantes by default)."""
    for aspirante in aspirantes or generate_aspirantes(10):
        _storage["sial"][aspirante["dni"]] = aspirante
