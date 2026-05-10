# By Carlos Dagorret (c) - 2026
import pytest
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError

from apps.persons.models import Person
from src.domain.enums import DataSource, PersonType
from src.domain.exceptions import InvalidDNI, InvalidEmail
from src.domain.person import Person as DomainPerson


@pytest.mark.unit
@pytest.mark.django_db
class TestPerson:
    def test_person_model_creation(self):
        person = Person.objects.create(
            dni="20123123",
            nombre="Ana Perez",
            email_personal="ana.perez@example.com",
            person_type=PersonType.STUDENT.value,
            source=DataSource.MANUAL.value,
        )
        assert person.id is not None
        assert person.dni == "20123123"

    def test_dni_validation_7_9_digits(self):
        invalid_dnies = ["123456", "1234567890", "abc1234"]
        for dni in invalid_dnies:
            domain_person = DomainPerson(
                id="p1",
                dni=dni,
                nombre="Nombre",
                email_personal="x@y.com",
                person_type=PersonType.STUDENT,
            )
            with pytest.raises(InvalidDNI):
                domain_person.validate()

    def test_dni_unique_constraint(self):
        Person.objects.create(
            dni="30123123",
            nombre="Uno",
            email_personal="uno@example.com",
            person_type=PersonType.STUDENT.value,
            source=DataSource.MANUAL.value,
        )
        with pytest.raises(IntegrityError):
            Person.objects.create(
                dni="30123123",
                nombre="Dos",
                email_personal="dos@example.com",
                person_type=PersonType.CIVILIAN.value,
                source=DataSource.MANUAL.value,
            )

    def test_email_validation_valid_invalid(self):
        valid = Person(
            dni="40123123",
            nombre="Valido",
            email_personal="valido@example.com",
            person_type=PersonType.STUDENT.value,
            source=DataSource.MANUAL.value,
        )
        valid.full_clean()

        invalid = Person(
            dni="40123124",
            nombre="Invalido",
            email_personal="invalido",
            person_type=PersonType.STUDENT.value,
            source=DataSource.MANUAL.value,
        )
        with pytest.raises(DjangoValidationError):
            invalid.full_clean()

        domain_invalid = DomainPerson(
            id="p2",
            dni="40123124",
            nombre="Invalido",
            email_personal="invalido",
            person_type=PersonType.STUDENT,
        )
        with pytest.raises(InvalidEmail):
            domain_invalid.validate()

    def test_to_domain_conversion(self, test_person):
        domain_person = test_person.to_domain()
        assert domain_person.id == str(test_person.id)
        assert domain_person.dni == test_person.dni
        assert domain_person.email_personal == test_person.email_personal

    def test_str_method(self, test_person):
        assert str(test_person) == f"{test_person.dni} - {test_person.nombre}"
