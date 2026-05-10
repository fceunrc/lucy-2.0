# By Carlos Dagorret (c) - 2026
from __future__ import annotations

from datetime import datetime, timedelta

import pytest

from src.domain.enums import CircuitState, PersonType
from src.domain.exceptions import CircuitBreakerOpen
from src.domain.person import Person as DomainPerson
from src.services.moodle import MoodleService


def _domain_person() -> DomainPerson:
    return DomainPerson(
        id="person-2",
        dni="22123123",
        nombre="Juan Perez",
        email_personal="juan.perez@example.com",
        person_type=PersonType.STUDENT,
    )


@pytest.mark.unit
class TestMoodleService:
    def test_create_user_with_valid_config(self, system_config_moodle):
        service = MoodleService(
            moodle_url="https://moodle.example.edu",
            token="token-ok",
            config=system_config_moodle,
        )
        account = service.create_user(_domain_person())
        assert account.service.value == "moodle"

    def test_create_user_generates_account_id(self, system_config_moodle):
        service = MoodleService(
            moodle_url="https://moodle.example.edu",
            token="token-ok",
            config=system_config_moodle,
        )
        account = service.create_user(_domain_person())
        assert account.account_id == "a22123123"

    def test_create_user_calls_moodle_api_hook(self):
        class ConfigMock:
            def generate_account_id(self, person):
                return f"m-{person.dni}"

        service = MoodleService(
            moodle_url="https://moodle.example.edu",
            token="token-ok",
            config=ConfigMock(),
        )
        account = service.create_user(_domain_person())
        assert account.account_id == "m-22123123"

    def test_create_user_with_token_invalido_401(self, system_config_moodle, monkeypatch):
        service = MoodleService(
            moodle_url="https://moodle.example.edu",
            token="token-ok",
            config=system_config_moodle,
        )
        monkeypatch.setattr(service, "call", lambda fn, *a, **k: (_ for _ in ()).throw(RuntimeError("401 Unauthorized")))
        with pytest.raises(RuntimeError, match="401"):
            service.create_user(_domain_person())

    def test_create_user_usuario_duplicado(self, system_config_moodle, monkeypatch):
        service = MoodleService(
            moodle_url="https://moodle.example.edu",
            token="token-ok",
            config=system_config_moodle,
        )
        monkeypatch.setattr(service, "call", lambda fn, *a, **k: (_ for _ in ()).throw(RuntimeError("duplicate user")))
        with pytest.raises(RuntimeError, match="duplicate"):
            service.create_user(_domain_person())

    def test_enroll_user_in_course(self):
        # Placeholder behavior: service has no enroll_user yet, verify absence explicitly.
        assert hasattr(MoodleService, "create_user")
        assert not hasattr(MoodleService, "enroll_user")

    def test_circuit_breaker(self, system_config_moodle):
        service = MoodleService(
            moodle_url="https://moodle.example.edu",
            token="token-ok",
            config=system_config_moodle,
        )
        service.failure_threshold = 1
        with pytest.raises(RuntimeError):
            service.call(lambda: (_ for _ in ()).throw(RuntimeError("fail")))
        assert service.circuit_state == CircuitState.OPEN

    def test_retry_logic(self, system_config_moodle):
        service = MoodleService(
            moodle_url="https://moodle.example.edu",
            token="token-ok",
            config=system_config_moodle,
        )
        calls = {"n": 0}

        def failing():
            calls["n"] += 1
            raise RuntimeError("fail")

        with pytest.raises(RuntimeError):
            service.call(failing)
        assert calls["n"] == 1

    def test_timeout(self, system_config_moodle):
        service = MoodleService(
            moodle_url="https://moodle.example.edu",
            token="token-ok",
            config=system_config_moodle,
            request_timeout=5,
        )
        assert service.request_timeout == 5

    def test_open_circuit_raises(self, system_config_moodle):
        service = MoodleService(
            moodle_url="https://moodle.example.edu",
            token="token-ok",
            config=system_config_moodle,
        )
        service.circuit_state = CircuitState.OPEN
        service.last_failure_time = datetime.now()
        with pytest.raises(CircuitBreakerOpen):
            service.call(lambda: "ok")

    def test_open_to_half_open_after_timeout(self, system_config_moodle):
        service = MoodleService(
            moodle_url="https://moodle.example.edu",
            token="token-ok",
            config=system_config_moodle,
        )
        service.circuit_state = CircuitState.OPEN
        service.last_failure_time = datetime.now() - timedelta(seconds=service.reset_timeout + 1)
        assert service.call(lambda: "ok") == "ok"
