"""External service mocks for local development and tests."""

from mocks.base_mock import BaseResponse, MockError
from mocks.moodle_mock import MoodleMock
from mocks.sial_mock import SialMock
from mocks.teams_mock import TeamsMock

__all__ = ["BaseResponse", "MockError", "MoodleMock", "SialMock", "TeamsMock"]
