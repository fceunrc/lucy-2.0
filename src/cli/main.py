"""Lucy 2.0 command-line entrypoint."""

import click

from src.cli.commands.actions import actions_group
from src.cli.commands.person import person_group


@click.group()
def cli() -> None:
    """Lucy 2.0 operational CLI."""


cli.add_command(person_group)
cli.add_command(actions_group)


def main() -> None:
    """Run the Lucy CLI."""
    cli()


if __name__ == "__main__":
    main()
