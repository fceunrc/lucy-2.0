# By Carlos Dagorret (c) - 2026
"""
File: src/cli/main.py
Description: CLI entry point con grupos Click.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import click


def _project_root() -> Path:
    """Return the repository root for direct script execution."""
    return Path(__file__).resolve().parents[2]


def bootstrap_environment() -> None:
    """Configure import paths and Django settings for CLI commands."""
    root = _project_root()
    root_value = str(root)
    if root_value not in sys.path:
        sys.path.insert(0, root_value)
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")


bootstrap_environment()


@click.group(name="lucy")
def lucy() -> None:
    """Lucy 2.0 operational CLI."""


def _register_commands() -> None:
    """Attach all top-level command groups to the Lucy CLI."""
    from src.cli.commands.accounts import accounts_group
    from src.cli.commands.actions import actions_group
    from src.cli.commands.batch import batch_group
    from src.cli.commands.health import health_group
    from src.cli.commands.person import person_group

    for command in (
        person_group,
        accounts_group,
        actions_group,
        batch_group,
        health_group,
    ):
        if command.name not in lucy.commands:
            lucy.add_command(command)


_register_commands()
cli = lucy


def main() -> None:
    """Run the Lucy CLI."""
    lucy(prog_name="lucy")


if __name__ == "__main__":
    main()
