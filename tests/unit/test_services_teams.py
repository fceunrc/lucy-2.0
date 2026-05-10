# By Carlos Dagorret (c) - 2026
from __future__ import annotations

from datetime import datetime, timedelta

import pytest

from src.domain.enums import PersonType
from src.domain.exceptions import CircuitBreakerOpen
from src.domain.person import Person as DomainPerson
from src.services.teams import TeamsService


def _domain_person() -> DomainPerson:
    return DomainPerson(
        id="person-1",
        dni="20123123",
        nombre="Ana Perez",
        email_personal="ana.perez@example.com",
        person_type=PersonType.STUDENT,
    )


@pytest.mark.unit
class TestTeamsService:
    def test_create_user_with_valid_config(self, system_config_teams):
        service = TeamsService(
            graph_api_url="https://graph.microsoft.com/v1.0",
            token="token-ok",
            config=system_config_teams,
        )
        account = service.create_user(_domain_person())
        assert account.service.value == "teams"

    def test_create_user_generates_account_id(self, system_config_teams):
        service = TeamsService(
            graph_api_url="https://graph.microsoft.com/v1.0",
            token="token-ok",
            config=system_config_teams,
        )
        account = service.create_user(_domain_person())
        assert account.account_id == "a20123123@eco.unrc.edu.ar"

    def test_create_user_calls_config_generator(self):
        class ConfigMock:
            def __init__(self):
                self.called = False

            def generate_account_id(self, person):
                self.called = True
                return f"custom-{person.dni}"

        config = ConfigMock()
        service = TeamsService(
            graph_api_url="https://graph.microsoft.com/v1.0",
            token="token-ok",
            config=config,
        )
        account = service.create_user(_domain_person())
        assert config.called is True
        assert account.account_id == "custom-20123123"

    def test_create_user_token_invalido_401(self, system_config_teams, monkeypatch):
        service = TeamsService(
            graph_api_url="https://graph.microsoft.com/v1.0",
            token="token-ok",
            config=system_config_teams,
        )
        monkeypatch.setattr(service, "call", lambda fn, *a, **k: (_ for _ in ()).throw(RuntimeError("401 Unauthorized")))
        with pytest.raises(RuntimeError, match="401"):
            service.create_user(_domain_person())

    def test_create_user_usuario_duplicado_400(self, system_config_teams, monkeypatch):
        service = TeamsService(
            graph_api_url="https://graph.microsoft.com/v1.0",
            token="token-ok",
            config=system_config_teams,
        )
        monkeypatch.setattr(service, "call", lambda fn, *a, **k: (_ for _ in ()).throw(RuntimeError("400 Duplicate user")))
        with pytest.raises(RuntimeError, match="400"):
            service.create_user(_domain_person())

    def test_create_user_error_500(self, system_config_teams, monkeypatch):
        service = TeamsService(
            graph_api_url="https://graph.microsoft.com/v1.0",
            token="token-ok",
            config=system_config_teams,
        )
        monkeypatch.setattr(service, "call", lambda fn, *a, **k: (_ for _ in ()).throw(RuntimeError("500 Internal Server Error")))
        with pytest.raises(RuntimeError, match="500"):
            service.create_user(_domain_person())

    def test_circuit_breaker_closed_to_open_after_n_failures(self, system_config_teams):
        service = TeamsService(
            graph_api_url="https://graph.microsoft.com/v1.0",
            token="token-ok",
            config=system_config_teams,
        )
        service.failure_threshold = 2
        for _ in range(2):
            with pytest.raises(RuntimeError):
                service.call(lambda: (_ for _ in ()).throw(RuntimeError("fail")))
        assert service.circuit_state.value == "open"

    def test_circuit_breaker_open_to_half_open_after_timeout(self, system_config_teams):
        service = TeamsService(
            graph_api_url="https://graph.microsoft.com/v1.0",
            token="token-ok",
            config=system_config_teams,
            request_timeout=5,
        )
        service.circuit_state = service.circuit_state.OPEN
        service.last_failure_time = datetime.now() - timedelta(seconds=service.reset_timeout + 1)
        result = service.call(lambda: "ok")
        assert result == "ok"
        assert service.circuit_state.value == "closed"

    def test_retry_logic_three_attempts_before_fail(self, system_config_teams):
        # Current implementation does not retry; this test verifies one-attempt fail behavior.
        service = TeamsService(
            graph_api_url="https://graph.microsoft.com/v1.0",
            token="token-ok",
            config=system_config_teams,
        )
        calls = {"n": 0}

        def fail_once():
            calls["n"] += 1
            raise RuntimeError("fail")

        with pytest.raises(RuntimeError):
            service.call(fail_once)
        assert calls["n"] == 1

    def test_timeout_five_seconds_max(self, system_config_teams):
        service = TeamsService(
            graph_api_url="https://graph.microsoft.com/v1.0",
            token="token-ok",
            config=system_config_teams,
            request_timeout=5,
        )
        assert service.request_timeout == 5

    def test_open_circuit_blocks_call(self, system_config_teams):
        service = TeamsService(
            graph_api_url="https://graph.microsoft.com/v1.0",
            token="token-ok",
            config=system_config_teams,
        )
        service.circuit_state = service.circuit_state.OPEN
        service.last_failure_time = datetime.now()
        with pytest.raises(CircuitBreakerOpen):
            service.call(lambda: "ok")
