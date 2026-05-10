# By Carlos Dagorret (c) - 2026
import pytest
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError

from apps.dashboard.models import SystemConfig


@pytest.mark.unit
@pytest.mark.django_db
class TestDashboardSystemConfig:
    def test_generate_account_id_teams(self, test_person, system_config_teams):
        assert (
            system_config_teams.generate_account_id(test_person)
            == f"a{test_person.dni}@eco.unrc.edu.ar"
        )

    def test_generate_account_id_moodle(self, test_person, system_config_moodle):
        assert system_config_moodle.generate_account_id(test_person) == f"a{test_person.dni}"

    def test_clean_rejects_invalid_prefix(self):
        config = SystemConfig(
            service=SystemConfig.SERVICE_TEAMS,
            prefix="a-",
            variable=SystemConfig.VARIABLE_DNI,
            suffix="@eco.unrc.edu.ar",
            domain="eco.unrc.edu.ar",
        )
        with pytest.raises(DjangoValidationError):
            config.clean()

    def test_clean_rejects_invalid_suffix(self):
        config = SystemConfig(
            service=SystemConfig.SERVICE_TEAMS,
            prefix="a",
            variable=SystemConfig.VARIABLE_DNI,
            suffix="@eco.unrc.edu.ar#",
            domain="eco.unrc.edu.ar",
        )
        with pytest.raises(DjangoValidationError):
            config.clean()

    def test_clean_accepts_empty_prefix_suffix(self):
        config = SystemConfig(
            service=SystemConfig.SERVICE_MOODLE,
            prefix="",
            variable=SystemConfig.VARIABLE_DNI,
            suffix="",
            domain="",
        )
        config.clean()

    def test_clean_validates_allowed_chars(self):
        config = SystemConfig(
            service=SystemConfig.SERVICE_TEAMS,
            prefix="abc123",
            variable=SystemConfig.VARIABLE_DNI,
            suffix="x9@eco.unrc.edu.ar",
            domain="eco.unrc.edu.ar",
        )
        config.clean()

    def test_str_returns_readable_format(self, system_config_teams):
        assert str(system_config_teams) == "Teams: a[dni]@eco.unrc.edu.ar"

    def test_unique_together_service(self, system_config_teams):
        with pytest.raises(IntegrityError):
            SystemConfig.objects.create(
                service=SystemConfig.SERVICE_TEAMS,
                prefix="b",
                variable=SystemConfig.VARIABLE_DNI,
                suffix="@eco.unrc.edu.ar",
                domain="eco.unrc.edu.ar",
            )
