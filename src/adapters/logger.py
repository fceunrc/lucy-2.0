# By Carlos Dagorret (c) - 2026
"""Logging adapter for Lucy modules."""

import logging


def get_logger(name: str) -> logging.Logger:
    """Return a configured logger by name."""
    return logging.getLogger(name)
