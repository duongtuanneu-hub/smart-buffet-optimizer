"""Copies of the price ledger that are checked before anyone relies on them.

A copy is one plain file next to a `.sha256` file. Restoring never destroys the ledger in use:
it is copied away first.
"""

from __future__ import annotations

import hashlib
import os
import sqlite3
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from smart_buffet.domain.errors import ConflictError, NotFoundError, StorageError
from smart_buffet.infrastructure.ledger_migrations import __name__ as MIGRATIONS
from smart_buffet.infrastructure.migrations import load_migrations
from smart_buffet.infrastructure.sqlite import _storage_errors
from smart_buffet.infrastructure.sqlite_ledger import APPLICATION_ID, SqlitePriceLedger, damage


@dataclass(frozen=True)
class BackupCheck:
    path: Path
    observations: int
    events: int
    problems: tuple[str, ...]


def refuse_repository(path: Path) -> None:
    """Prices as read from shops stay on this machine (D-74), so never inside a Git folder."""
    for folder in path.resolve().parents:
        if (folder / ".git").exists():
            raise ConflictError(
                "sổ giá và bản sao lưu không được nằm trong thư mục Git; hãy chọn nơi khác"
            )


def back_up(ledger: Path, folder: Path) -> BackupCheck:
    """While others keep reading and writing. The copy is checked before it gets its final name."""
    refuse_repository(folder / "x")
    if not ledger.is_file():
        raise NotFoundError("there is no price ledger yet")
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    target = folder / f"price-ledger-{stamp}.sqlite3"
    partial = target.with_name(f"{target.name}.partial")
    try:
        folder.mkdir(mode=0o700, parents=True, exist_ok=True)
        os.close(os.open(partial, os.O_CREAT | os.O_EXCL | os.O_RDWR, 0o600))
    except OSError as error:
        raise StorageError("không tạo được file sao lưu") from error
    try:
        with _storage_errors():
            source = sqlite3.connect(f"{ledger.resolve().as_uri()}?mode=ro", uri=True)
            copy = sqlite3.connect(partial)
            try:
                source.backup(copy)
                copy.execute("PRAGMA journal_mode = DELETE")  # one file, without side files
            finally:
                copy.close()
                source.close()
        checked = _inspect(partial)
        if checked.problems:
            raise StorageError("bản sao lưu không đạt kiểm tra: " + "; ".join(checked.problems[:3]))
        _write_private(_sum_file(target), f"{_sha256(partial)}  {target.name}\n")
        partial.rename(target)
    except BaseException:
        partial.unlink(missing_ok=True)
        raise
    return BackupCheck(target, checked.observations, checked.events, ())


def verify(backup: Path) -> BackupCheck:
    """Whether the copy is the one that was made, and whether every row still says the same."""
    if not backup.is_file():
        raise NotFoundError("không có file sao lưu này")
    problems = []
    try:
        expected = _sum_file(backup).read_text("utf-8").split()[0]
        if expected != _sha256(backup):
            problems.append("nội dung file khác lúc sao lưu")
    except (OSError, IndexError):
        problems.append("không có file .sha256 đi kèm nên không biết file có đổi không")
    checked = _inspect(backup)
    return BackupCheck(backup, checked.observations, checked.events, (*problems, *checked.problems))


def restore(backup: Path, ledger: Path, *, replace: bool, safety_folder: Path) -> Path | None:
    """Returns the copy made of the ledger that was there. Refuses a damaged backup."""
    refuse_repository(ledger)
    checked = verify(backup)
    if checked.problems:
        raise StorageError("bản sao lưu không đạt kiểm tra: " + "; ".join(checked.problems[:3]))
    kept = None
    if ledger.exists():
        if not replace:
            raise ConflictError("đã có sổ giá ở đây; thêm --replace để thay sau khi sao lưu nó")
        kept = back_up(ledger, safety_folder).path
    SqlitePriceLedger.create(ledger)
    with _storage_errors():
        source = sqlite3.connect(f"{backup.resolve().as_uri()}?mode=ro&immutable=1", uri=True)
        target = sqlite3.connect(f"{ledger.resolve().as_uri()}?mode=rw", uri=True, timeout=5)
        try:
            source.backup(target)  # one transaction: readers see the old ledger or the new one
        finally:
            target.close()
            source.close()
    SqlitePriceLedger.open(ledger)
    return kept


def _inspect(path: Path) -> BackupCheck:
    """Without changing the file or leaving anything beside it."""
    try:
        connection = sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro&immutable=1", uri=True)
    except sqlite3.Error as error:
        raise StorageError("không mở được file sao lưu") from error
    try:
        connection.row_factory = sqlite3.Row
        if connection.execute("PRAGMA application_id").fetchone()[0] != APPLICATION_ID:
            return BackupCheck(path, 0, 0, ("đây không phải sổ giá",))
        version = connection.execute("PRAGMA user_version").fetchone()[0]
        if version > len(load_migrations(MIGRATIONS)):
            return BackupCheck(path, 0, 0, ("được tạo bởi phiên bản mới hơn",))
        problems = damage(connection)
        observations = connection.execute("SELECT count(*) FROM price_observations").fetchone()[0]
        events = connection.execute("SELECT count(*) FROM ledger_events").fetchone()[0]
        return BackupCheck(path, observations, events, tuple(problems))
    except sqlite3.Error:
        return BackupCheck(path, 0, 0, ("file hỏng hoặc không phải SQLite",))
    finally:
        connection.close()


def _sum_file(path: Path) -> Path:
    return path.with_name(f"{path.name}.sha256")


def _sha256(path: Path) -> str:
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def _write_private(path: Path, text: str) -> None:
    with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "w") as file:
        file.write(text)
