"""SQLite locking, busy handling and error translation shared by both stores."""

import sqlite3
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager

from smart_buffet.shared.errors import StorageBusyError, StorageError

# Closing a new file drops every lock this process has on it, so threads create one at a time.
OPENING = threading.Lock()
_BUSY_CODES = (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED)


@contextmanager
def storage_errors() -> Iterator[None]:
    try:
        yield
    except sqlite3.Error as error:
        code = getattr(error, "sqlite_errorcode", None)
        if code is not None and code & 0xFF in _BUSY_CODES:
            raise StorageBusyError("the database is busy, try again") from error
        raise StorageError("the database cannot be read or written") from error


def use_wal(connection: sqlite3.Connection, timeout_s: float) -> None:
    """Readers and a writer do not block each other. The setting stays in the file.

    When two processes switch at the same moment, SQLite reports "busy" at once instead of
    honouring the connection's timeout, so the waiting is done here.
    """
    deadline = time.monotonic() + timeout_s
    while True:
        try:
            connection.execute("PRAGMA journal_mode = WAL")
            return
        except sqlite3.OperationalError as error:
            if error.sqlite_errorcode & 0xFF not in _BUSY_CODES or time.monotonic() >= deadline:
                raise
        time.sleep(0.02)
