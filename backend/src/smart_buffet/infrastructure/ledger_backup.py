"""Copies of the price ledger that are checked before anyone relies on them.

A copy is one plain file next to a `.sha256` file. Restoring never destroys the ledger in use:
it is copied away first, or moved aside when it is too damaged to copy.
"""

from __future__ import annotations

import hashlib
import os
import sqlite3
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from smart_buffet.domain.errors import (
    ConflictError,
    NotFoundError,
    SmartBuffetError,
    StorageError,
)
from smart_buffet.infrastructure.ledger_migrations import __name__ as MIGRATIONS
from smart_buffet.infrastructure.migrations import load_migrations
from smart_buffet.infrastructure.sqlite import _storage_errors
from smart_buffet.infrastructure.sqlite_ledger import (
    APPLICATION_ID,
    WAIT_S,
    SqlitePriceLedger,
    damage,
)

# What SQLite says of a file it can open but not make sense of. A locked one is not broken.
_BROKEN = (sqlite3.SQLITE_ERROR, sqlite3.SQLITE_CORRUPT, sqlite3.SQLITE_NOTADB)
_HEADER = b"SQLite format 3\0"
_BY_HAND = "nếu đây là sổ bị hỏng, hãy tự dời nó cùng file -wal, -shm sang chỗ khác rồi khôi phục"


@dataclass(frozen=True)
class BackupCheck:
    path: Path
    observations: int
    events: int
    problems: tuple[str, ...]


def refuse_repository(path: Path) -> None:
    """Prices as read from shops stay on this machine (D-74), so never inside a Git folder. Nothing
    in a folder tells that it is the work tree of a repository elsewhere (`--work-tree`)."""
    for folder in path.resolve().parents:
        # A bare repository has no `.git`. Its HEAD may be a link to a branch without a commit.
        head = folder / "HEAD"
        bare = (head.is_file() or head.is_symlink()) and all(
            (folder / name).is_dir() for name in ("objects", "refs")
        )
        if bare or (folder / ".git").exists():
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
    except (OSError, ValueError, IndexError):
        problems.append("không có file .sha256 đi kèm nên không biết file có đổi không")
    checked = _inspect(backup)
    return BackupCheck(backup, checked.observations, checked.events, (*problems, *checked.problems))


def restore(backup: Path, ledger: Path, *, replace: bool, safety_folder: Path) -> Path | None:
    """Returns where the ledger that was there went. Refuses a damaged backup.

    A ledger that is itself damaged cannot be copied, so it is moved aside instead.
    """
    refuse_repository(ledger)
    checked = verify(backup)
    if checked.problems:
        raise StorageError("bản sao lưu không đạt kiểm tra: " + "; ".join(checked.problems[:3]))
    kept = None
    existed = ledger.exists()
    if existed:
        if not replace:
            raise ConflictError("đã có sổ giá ở đây; thêm --replace để thay sau khi giữ lại nó")
        if _is_damaged(ledger):
            kept, existed = _move_aside(ledger), False
    try:
        SqlitePriceLedger.create(ledger)
        copy = _replace_contents(ledger, backup, safety_folder if existed else None)
        SqlitePriceLedger.open(ledger)
    except SmartBuffetError as error:
        if kept is None:
            raise
        raise StorageError(f"{error}; chưa khôi phục được, sổ cũ đã dời sang {kept}") from error
    return copy or kept


def _is_damaged(ledger: Path) -> bool:
    """Refuses a file that belongs to another program or to a newer version of this one."""
    if ledger.suffix != ".sqlite3":  # with that name, a broken beginning is a broken ledger
        try:
            with ledger.open("rb") as file:
                start = file.read(len(_HEADER))
        except OSError as error:
            raise StorageError("không đọc được file ở đây") from error
        if start not in (_HEADER, b""):
            raise ConflictError(f"file ở đây không phải sổ giá, nên không thay; {_BY_HAND}")
    with _storage_errors():
        # Not read-only: after a crash SQLite first has to bring the side files in order.
        connection = sqlite3.connect(
            f"{ledger.resolve().as_uri()}?mode=rw", uri=True, timeout=WAIT_S
        )
        try:
            connection.row_factory = sqlite3.Row
            owner = connection.execute("PRAGMA application_id").fetchone()[0]
            filled = connection.execute("SELECT 1 FROM sqlite_master LIMIT 1").fetchone()
            if owner != APPLICATION_ID and (owner or filled):
                raise ConflictError(f"file ở đây không phải sổ giá, nên không thay; {_BY_HAND}")
            version = connection.execute("PRAGMA user_version").fetchone()[0]
            if version > len(load_migrations(MIGRATIONS)):
                raise ConflictError(
                    f"sổ ở đây do phiên bản mới hơn tạo, nên không thay; {_BY_HAND}"
                )
            return bool(filled) and bool(damage(connection))
        except sqlite3.DatabaseError as error:
            if getattr(error, "sqlite_errorcode", 0) & 0xFF not in _BROKEN:
                raise
            return True
        finally:
            connection.close()


def _move_aside(ledger: Path) -> Path:
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    target = ledger.with_name(f"{ledger.name}.damaged-{stamp}")
    try:
        # The side files may hold rows the main file lacks; SQLite finds them by the name.
        for end in ("-wal", "-shm"):
            side = ledger.with_name(ledger.name + end)
            if side.exists():
                side.chmod(0o600)
                side.rename(target.with_name(target.name + end))
        ledger.chmod(0o600)
        ledger.rename(target)
    except OSError as error:
        raise StorageError("không dời được sổ hỏng sang chỗ khác") from error
    return target


def _replace_contents(ledger: Path, backup: Path, safety_folder: Path | None) -> Path | None:
    """In one transaction, so readers see the old ledger or the new one.

    The safety copy is made after the lock is taken: nothing can be written between the two.
    """
    kept = None
    with _storage_errors():
        connection = sqlite3.connect(
            f"{ledger.resolve().as_uri()}?mode=rw", uri=True, timeout=WAIT_S, isolation_level=None
        )
        try:
            connection.row_factory = sqlite3.Row
            connection.execute(
                "ATTACH ? AS source", (f"{backup.resolve().as_uri()}?mode=ro&immutable=1",)
            )
            connection.execute("BEGIN IMMEDIATE")
            if safety_folder is not None:
                kept = back_up(ledger, safety_folder).path
            for kind in ("trigger", "table"):  # an index goes with its table
                old = connection.execute(
                    "SELECT name FROM main.sqlite_master WHERE type = ? AND sql IS NOT NULL",
                    (kind,),
                ).fetchall()
                for name in (row[0] for row in old if not row[0].startswith("sqlite_")):
                    connection.execute(f'DROP {kind} "{name}"')
            for name, sql in _definitions(connection, "table"):
                connection.execute(sql)
                connection.execute(f'INSERT INTO main."{name}" SELECT * FROM source."{name}"')
            for kind in ("index", "trigger"):
                for _, sql in _definitions(connection, kind):
                    connection.execute(sql)
            version = connection.execute("PRAGMA source.user_version").fetchone()[0]
            connection.execute(f"PRAGMA main.user_version = {version}")
            problems = damage(connection)
            if problems:
                raise StorageError("khôi phục không đạt kiểm tra: " + "; ".join(problems[:3]))
            connection.execute("COMMIT")
        finally:
            if connection.in_transaction:
                connection.execute("ROLLBACK")
            connection.close()
    return kept


def _definitions(connection: sqlite3.Connection, kind: str) -> list[tuple[str, str]]:
    """`verify` has compared them with those of a new ledger, so they are safe to run."""
    rows = connection.execute(
        "SELECT name, sql FROM source.sqlite_master WHERE type = ? AND sql IS NOT NULL", (kind,)
    )
    return [(row[0], row[1]) for row in rows.fetchall() if not row[0].startswith("sqlite_")]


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
