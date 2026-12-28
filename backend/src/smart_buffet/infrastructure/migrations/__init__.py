"""Versioned database schema: file 0001_*.sql brings an empty database to version 1, and so on.

A published file is never edited. A change of the schema is a new file.
"""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator, Sequence
from importlib import resources

from smart_buffet.domain.errors import StorageError

APPLICATION_ID = 0x53424F31  # "SBO1", so that we never touch another program's database


def load_migrations(package: str = __package__) -> tuple[str, ...]:
    files = sorted(
        (f for f in resources.files(package).iterdir() if f.name.endswith(".sql")),
        key=lambda f: f.name,
    )
    if not files:
        raise StorageError("the database migrations are missing from this installation")
    for number, file in enumerate(files, start=1):
        if not file.name.startswith(f"{number:04d}_"):
            raise StorageError("database migrations must be numbered without gaps")
    return tuple(file.read_text("utf-8") for file in files)


def migrate(
    connection: sqlite3.Connection,
    migrations: Sequence[str] | None = None,
    application_id: int = APPLICATION_ID,
) -> int:
    """Bring the database to the newest version and return it.

    Each step is one transaction, together with its version number: it happens completely or not
    at all. `connection` must be in autocommit mode.
    """
    steps = load_migrations() if migrations is None else migrations
    while True:
        # The lock comes before reading the version, so two starting processes take turns.
        connection.execute("BEGIN IMMEDIATE")
        try:
            version = _version(connection, application_id)
            if version > len(steps):
                raise StorageError("the database was made by a newer version of this application")
            if version == len(steps):
                connection.execute("ROLLBACK")
                return version
            for statement in _statements(steps[version]):
                connection.execute(statement)
            connection.execute(f"PRAGMA application_id = {application_id}")
            connection.execute(f"PRAGMA user_version = {version + 1}")
            connection.execute("COMMIT")
        except BaseException:
            if connection.in_transaction:
                connection.execute("ROLLBACK")
            raise


def _version(connection: sqlite3.Connection, application_id: int) -> int:
    version = int(connection.execute("PRAGMA user_version").fetchone()[0])
    owner = int(connection.execute("PRAGMA application_id").fetchone()[0])
    has_tables = connection.execute("SELECT 1 FROM sqlite_master LIMIT 1").fetchone() is not None
    if owner != application_id and (version or owner or has_tables):
        raise StorageError("the file is a database of another application")
    return version


def _statements(script: str) -> Iterator[str]:
    """`executescript` would commit first and break the transaction, so split by hand."""
    pending = ""
    for line in script.splitlines(keepends=True):
        pending += line
        if sqlite3.complete_statement(pending):
            yield pending
            pending = ""
    if any(line.strip() and not line.strip().startswith("--") for line in pending.splitlines()):
        raise StorageError("a database migration ends in the middle of a statement")
