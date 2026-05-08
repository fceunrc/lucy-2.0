"""Mock SIAL data source for local development."""

from src.domain.enums import DataSource, PersonStatus, PersonType
from src.domain.person import Person


class SialMock:
    """In-memory SIAL lookup mock."""

    def get_person_by_dni(self, dni: str) -> Person:
        """Return a deterministic person for a DNI."""
        return Person(
            id=f"sial-{dni}",
            dni=dni,
            nombre=f"Persona {dni}",
            email_personal=f"{dni}@example.edu",
            person_type=PersonType.STUDENT,
            status=PersonStatus.ACTIVE,
            source=DataSource.SIAL,
        )
