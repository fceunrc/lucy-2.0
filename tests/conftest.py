# By Carlos Dagorret (c) - 2026
from __future__ import annotations

from unittest.mock import Mock

import pytest
from django.contrib.auth import get_user_model

from apps.dashboard.models import SystemConfig
from apps.persons.models import Person
from src.domain.enums import DataSource, PersonType


@pytest.fixture(autouse=True)
def service_settings(settings):
    settings.TEAMS_GRAPH_API_URL = "https://graph.microsoft.com/v1.0"
    settings.TEAMS_TOKEN = "test-token"
    settings.MOODLE_URL = "https://moodle.example.edu"
    settings.MOODLE_TOKEN = "test-token"
    settings.MOCK_SERVER_URL = "http://localhost:8001"
    settings.CELERY_BROKER_URL = "redis://localhost:6379/0"
    return settings


@pytest.fixture
def admin_user(db):
    user_model = get_user_model()
    return user_model.objects.create_superuser(
        username="admin",
        email="admin@example.com",
        password="adminpass123",
    )


@pytest.fixture
def test_person(db):
    return Person.objects.create(
        dni="99999999",
        nombre="Persona Test",
        email_personal="persona.test@example.com",
        person_type=PersonType.STUDENT.value,
        source=DataSource.MANUAL.value,
    )


@pytest.fixture
def system_config_teams(db):
    return SystemConfig.objects.create(
        service=SystemConfig.SERVICE_TEAMS,
        prefix="a",
        variable=SystemConfig.VARIABLE_DNI,
        suffix="@eco.unrc.edu.ar",
        domain="eco.unrc.edu.ar",
    )


@pytest.fixture
def system_config_moodle(db):
    return SystemConfig.objects.create(
        service=SystemConfig.SERVICE_MOODLE,
        prefix="a",
        variable=SystemConfig.VARIABLE_DNI,
        suffix="",
        domain="",
    )


@pytest.fixture
def mock_teams_api(monkeypatch):
    mock_post = Mock()
    monkeypatch.setattr("requests.post", mock_post)
    return mock_post


@pytest.fixture
def mock_moodle_api(monkeypatch):
    mock_post = Mock()
    monkeypatch.setattr("requests.post", mock_post)
    return mock_post
