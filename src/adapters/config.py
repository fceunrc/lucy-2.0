# By Carlos Dagorret (c) - 2026
"""Configuration adapter for framework-independent code."""

import os
from dataclasses import dataclass
from typing import Mapping, Optional


@dataclass(frozen=True)
class AppConfig:
    """Configuration values required by service clients."""

    teams_graph_api_url: str
    teams_token: str
    moodle_url: str
    moodle_token: str
    email_host: str
    email_port: int


def load_config(values: Optional[Mapping[str, str]] = None) -> AppConfig:
    """Load Lucy configuration from a mapping or process environment."""
    source = values if values is not None else os.environ
    return AppConfig(
        teams_graph_api_url=source.get(
            "TEAMS_GRAPH_API_URL", "https://graph.microsoft.com/v1.0"
        ),
        teams_token=source.get("TEAMS_TOKEN", ""),
        moodle_url=source.get("MOODLE_URL", ""),
        moodle_token=source.get("MOODLE_TOKEN", ""),
        email_host=source.get("EMAIL_HOST", "smtp.gmail.com"),
        email_port=int(source.get("EMAIL_PORT", "587")),
    )
