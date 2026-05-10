# By Carlos Dagorret (c) - 2026
"""
File: src/cli/outputs.py
Description: Helpers de tablas para outputs CLI.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING

import click

if TYPE_CHECKING:
    from apps.persons.models import Person
    from apps.user_accounts.models import UserAccount


def print_person(person_obj: "Person") -> None:
    """Print a person as a two-column table."""
    rows = [
        ("ID", str(person_obj.id)),
        ("DNI", person_obj.dni),
        ("Nombre", person_obj.nombre),
        ("Email", person_obj.email_personal),
        ("Type", person_obj.person_type),
        ("Status", person_obj.status),
    ]
    _print_table(("Field", "Value"), rows)


def print_persons(persons: Sequence["Person"]) -> None:
    """Print multiple people as a table."""
    rows = [
        (
            str(person.id),
            person.dni,
            person.nombre,
            person.email_personal,
            person.person_type,
            person.status,
        )
        for person in persons
    ]
    _print_table(("ID", "DNI", "Nombre", "Email", "Type", "Status"), rows)


def print_account(account_obj: "UserAccount") -> None:
    """Print a user account as a two-column table."""
    rows = [
        ("ID", str(account_obj.id)),
        ("Person ID", str(account_obj.person_id)),
        ("Service", account_obj.service),
        ("Account ID", account_obj.account_id),
        ("Status", account_obj.status),
    ]
    _print_table(("Field", "Value"), rows)


def print_accounts(accounts: Sequence["UserAccount"]) -> None:
    """Print multiple user accounts as a table."""
    rows = [
        (
            str(account.id),
            str(account.person_id),
            account.service,
            account.account_id,
            account.status,
        )
        for account in accounts
    ]
    _print_table(
        ("ID", "Person ID", "Service", "Account ID", "Status"),
        rows,
    )


def print_health(health_dict: Mapping[str, Mapping[str, object]]) -> None:
    """Print health-check results as a formatted table."""
    rows: list[tuple[str, str, str]] = []
    for service, result in health_dict.items():
        ok = bool(result.get("ok", False))
        status = "\u2713 OK" if ok else "\u2717 FAIL"
        rows.append((service, status, str(result.get("details", ""))))
    _print_table(("Service", "Status", "Details"), rows)


def _print_table(
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
) -> None:
    """Render a simple left-aligned table to stdout."""
    column_count = len(headers)
    widths = [len(header) for header in headers]
    for row in rows:
        for index in range(column_count):
            widths[index] = max(widths[index], len(str(row[index])))

    header_line = _format_row(headers, widths)
    separator = _format_row(tuple("-" * width for width in widths), widths)
    click.echo(header_line)
    click.echo(separator)
    for row in rows:
        click.echo(_format_row(row, widths))


def _format_row(row: Sequence[str], widths: Sequence[int]) -> str:
    """Return one padded table row."""
    values = [
        str(value).ljust(widths[index]) for index, value in enumerate(row)
    ]
    return "  ".join(values)
