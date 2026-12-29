"""The price ledger in its own SQLite file, apart from the database the app uses.

The schema refuses to change or delete a row; this module only ever inserts. Each operation opens
its own connection, so it can be used from many threads and processes.
"""

from __future__ import annotations

import json
import math
import os
import sqlite3
from collections import Counter, defaultdict
from collections.abc import Callable, Iterable, Iterator, Mapping
from contextlib import contextmanager, suppress
from datetime import UTC, datetime
from functools import wraps
from pathlib import Path
from typing import Any, Literal, TypeVar

from smart_buffet.application.ledger_ports import (
    Changes,
    KnownObservations,
    LedgerEvent,
    LedgerState,
)
from smart_buffet.domain.errors import ConflictError, NotFoundError, StorageError
from smart_buffet.domain.price_ledger import (
    LARGEST,
    OLDER_RULES,
    RULE_VERSION,
    SMALLEST,
    Correction,
    DishIngredient,
    Ingredient,
    IngredientSpec,
    MenuDish,
    Observation,
    OwnerBasis,
    OwnerGroup,
    OwnerStatus,
    ReadMethod,
    ReadStatus,
    Release,
    ReleaseAction,
    ReleaseDecision,
    ReleaseEvidence,
    ReleaseKind,
    ReleasePrice,
    ReleaseRules,
    Review,
    RightsBasis,
    RightsCheck,
    RightsDecision,
    RightsScope,
    RightsStatus,
    Role,
    RoleBasis,
    Source,
    TermsFinding,
    Verdict,
    VerificationLock,
    VerificationOpening,
    content_hash,
    release_of,
)
from smart_buffet.infrastructure.migrations import load_migrations, migrate
from smart_buffet.infrastructure.sqlite import (
    _OPENING,
    _storage_errors,
    _use_wal,
)

T = TypeVar("T")

APPLICATION_ID = 0x53424F50  # "SBOP": neither the app nor the ledger can open the other's file
MIGRATIONS = "smart_buffet.infrastructure.ledger_migrations"
NEWEST = 2**62  # an event no ledger reaches
WAIT_S = 60.0  # a large import holds the lock for many seconds, and another writer can wait


class SqlitePriceLedger:
    """Use `open` for a file that exists and `create` for a new one."""

    def __init__(self, path: Path, busy_timeout_s: float = WAIT_S) -> None:
        self.path = path
        self._uri = path.resolve().as_uri()
        self._busy_timeout_s = busy_timeout_s

    @classmethod
    def create(cls, path: Path, busy_timeout_s: float = WAIT_S) -> SqlitePriceLedger:
        """Leaves an existing ledger as it is."""
        with _OPENING:
            try:
                path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
                # Only the owner may read it, and SQLite gives its side files the same permissions.
                os.close(os.open(path, os.O_CREAT | os.O_EXCL | os.O_RDWR, 0o600))
            except FileExistsError:
                pass
            except OSError as error:
                raise StorageError("the ledger cannot be created") from error
            return cls._upgrade(path, busy_timeout_s)

    @classmethod
    def open(cls, path: Path, busy_timeout_s: float = WAIT_S) -> SqlitePriceLedger:
        if not path.is_file():
            raise NotFoundError("there is no price ledger yet")
        with _OPENING:
            return cls._upgrade(path, busy_timeout_s)

    @classmethod
    def _upgrade(cls, path: Path, busy_timeout_s: float) -> SqlitePriceLedger:
        ledger = cls(path, busy_timeout_s)
        steps = load_migrations(MIGRATIONS)
        with _storage_errors(), ledger._connection() as connection:
            # Migrating takes the write lock. Somebody who only wants to read should not wait for
            # an import to end, so an up-to-date ledger is left alone.
            found = [
                connection.execute(f"PRAGMA {name}").fetchone()[0]
                for name in ("application_id", "user_version", "journal_mode")
            ]
            if found != [APPLICATION_ID, len(steps), "wal"]:
                migrate(connection, steps, APPLICATION_ID)
                _use_wal(connection, busy_timeout_s)
        return ledger

    # -- PriceLedgerRepository -----------------------------------------------------------------

    def append(
        self,
        kind: str,
        actor: str,
        note: str,
        change: Callable[[LedgerState, KnownObservations], Changes],
        *,
        dry_run: bool = False,
    ) -> int | None:
        try:
            with self._transaction("IMMEDIATE") as connection:
                changes = change(_state(connection, NEWEST), _Known(connection))
                if changes.empty:
                    return None
                event = connection.execute(
                    "INSERT INTO ledger_events (kind, actor, note, recorded_at)"
                    " VALUES (?, ?, ?, ?)",
                    (kind, actor, note, datetime.now(UTC).isoformat(timespec="seconds")),
                ).lastrowid
                assert event is not None
                _save(connection, event, changes)
                if not dry_run:
                    return event
                # Also the constraints that are only checked at the end.
                if connection.execute("PRAGMA foreign_key_check").fetchone():
                    raise ConflictError("a row refers to something that does not exist")
                connection.execute("ROLLBACK")
                return None
        except StorageError as error:
            if isinstance(error.__cause__, sqlite3.IntegrityError):
                raise ConflictError(_reason(error.__cause__)) from error
            raise

    def state(self, as_of: int | None = None) -> LedgerState:
        with self._transaction("DEFERRED") as connection:
            return _state(connection, NEWEST if as_of is None else as_of)

    def observations(
        self,
        as_of: int | None = None,
        *,
        spec_id: str | None = None,
        after: int = 0,
        or_seen_after: str = "",
    ) -> Iterator[Observation]:
        clauses = ["event_id <= ?"]
        values: list[int | str | None] = [NEWEST if as_of is None else as_of]
        if or_seen_after:
            clauses.append("(event_id > ? OR observed_date > ?)")
            values += [after, or_seen_after]
        else:
            clauses.append("event_id > ?")
            values.append(after)
        if spec_id is not None:
            clauses.append("spec_id IS ?")
            values.append(spec_id or None)
        with self._transaction("DEFERRED") as connection:
            rows = connection.execute(
                f"SELECT * FROM price_observations WHERE {' AND '.join(clauses)}"
                " ORDER BY spec_id, id",
                values,
            )
            for row in rows:
                yield _observation(row)

    def observation(self, observation_id: str) -> Observation:
        with self._transaction("DEFERRED") as connection:
            row = connection.execute(
                "SELECT * FROM price_observations WHERE id = ?", (observation_id,)
            ).fetchone()
            if row is None:
                raise NotFoundError("observation not found")
            return _observation(row)

    def observation_hashes(self, as_of: int | None = None) -> Iterator[str]:
        with self._transaction("DEFERRED") as connection:
            rows = connection.execute(
                "SELECT id, content_hash FROM price_observations WHERE event_id <= ? ORDER BY id",
                (NEWEST if as_of is None else as_of,),
            )
            for row in rows:
                yield row["content_hash"]

    def release(self, release_id: str) -> Release:
        with self._transaction("DEFERRED") as connection:
            found = _full_release(connection, release_id)
            if found is None:
                raise NotFoundError("release not found")
            return found

    def evidence_of(self, release_id: str) -> list[Observation]:
        with self._transaction("DEFERRED") as connection:
            rows = connection.execute(
                "SELECT o.* FROM release_evidence AS e"
                " JOIN price_observations AS o ON o.id = e.observation_id"
                " WHERE e.release_id = ? ORDER BY e.spec_id, e.observation_id",
                (release_id,),
            )
            return [_observation(row) for row in rows]

    def events(self) -> list[LedgerEvent]:
        with self._transaction("DEFERRED") as connection:
            rows = connection.execute("SELECT * FROM ledger_events ORDER BY id").fetchall()
        return [LedgerEvent(**dict(row)) for row in rows]

    def damage(self) -> list[str]:
        with self._transaction("DEFERRED") as connection:
            return damage(connection)

    # -- Connections ---------------------------------------------------------------------------

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        """Fails when the file is gone, instead of quietly starting with an empty one."""
        connection = sqlite3.connect(
            f"{self._uri}?mode=rw",
            uri=True,
            timeout=self._busy_timeout_s,
            isolation_level=None,  # transactions are opened and closed explicitly below
        )
        try:
            connection.row_factory = sqlite3.Row
            connection.execute("PRAGMA foreign_keys = ON")
            yield connection
        finally:
            connection.close()

    @contextmanager
    def _transaction(self, kind: Literal["DEFERRED", "IMMEDIATE"]) -> Iterator[sqlite3.Connection]:
        """Commits at the end. Any exception rolls everything back."""
        with _storage_errors(), _readable(), self._connection() as connection:
            connection.execute(f"BEGIN {kind}")
            try:
                yield connection
                if connection.in_transaction:
                    connection.execute("COMMIT")
            finally:
                if connection.in_transaction:
                    connection.execute("ROLLBACK")


class _UnreadableRow(Exception):
    """A stored row that no version of this program could have written."""


@contextmanager
def _readable() -> Iterator[None]:
    try:
        yield
    except _UnreadableRow as error:
        raise StorageError("sổ giá có dòng không đọc được; hãy chạy lệnh validate") from error


class _Known:
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._connection = connection
        self._days: list[tuple[str, str, str]] | None = None

    def stored(self, observation_id: str) -> Observation | None:
        row = self._connection.execute(
            "SELECT * FROM price_observations WHERE id = ?", (observation_id,)
        ).fetchone()
        return None if row is None else _observation(row)

    def with_duplicate_key(self, key: str) -> tuple[str, ...]:
        rows = self._connection.execute(
            "SELECT id FROM price_observations WHERE duplicate_key = ? ORDER BY id", (key,)
        )
        return tuple(row[0] for row in rows)

    def last_verification_day(self, source_id: str, host: str) -> str:
        if self._days is None:  # asked for every row of an import, which adds none until its end
            self._days = [
                tuple(row)
                for row in self._connection.execute(
                    "SELECT source_id, page_host, max(observed_date) FROM price_observations"
                    " WHERE role = 'verification' GROUP BY source_id, page_host"
                )
            ]
        days = (day for source, page, day in self._days if source == source_id or page == host)
        return max(days, default="")


def _reason(error: sqlite3.IntegrityError) -> str:
    """The schema's own message. SQLite's names tables and columns, which helps nobody."""
    text = str(error)
    own = text.startswith("ledger: ")
    return text.removeprefix("ledger: ") if own else "dữ liệu trái với quy tắc của sổ giá"


# -- Writing -----------------------------------------------------------------------------------


def _insert(
    connection: sqlite3.Connection, table: str, event: int, rows: Iterable[Mapping[str, Any]]
) -> None:
    """Table and column names come from this module, never from a caller."""
    statement = ""
    for row in rows:
        if not statement:
            names = [*row, "event_id"]
            marks = ", ".join("?" * len(names))
            statement = f"INSERT INTO {table} ({', '.join(names)}) VALUES ({marks})"
        connection.execute(statement, (*row.values(), event))


def _save(connection: sqlite3.Connection, event: int, changes: Changes) -> None:
    def add(table: str, rows: Iterable[Mapping[str, Any]]) -> None:
        _insert(connection, table, event, rows)

    def hashed(records: Iterable[Any]) -> Iterator[dict[str, Any]]:
        return ({**vars(r), "content_hash": content_hash(r)} for r in records)

    # What others refer to comes first.
    add("ingredients", hashed(changes.ingredients))
    add(
        "ingredient_specs",
        ({**row, "forms": " ".join(row["forms"])} for row in hashed(changes.specs)),
    )
    add("restaurants", ({"id": i, "name": name} for i, name in changes.restaurants))
    add("dishes", (vars(d) for d in changes.dishes))
    add("dish_ingredients", (vars(d) for d in changes.dish_ingredients))
    add("owner_groups", hashed(changes.groups))
    add("sources", hashed(changes.sources))
    add("source_owners", ({"source_id": s, "owner_group_id": g} for s, g in changes.owners))
    add("rights_checks", hashed(changes.checks))
    add("rights_decisions", hashed(changes.decisions))
    add(
        "price_observations",
        (
            {
                **vars(o),
                "price_per_kg": o.price_per_kg,
                "conversion": o.conversion,
                "content_hash": content_hash(o),
                "duplicate_key": o.duplicate_key,
                "page_host": o.page_host,
            }
            for o in changes.observations
        ),
    )
    add("observation_corrections", hashed(changes.corrections))
    add("observation_reviews", hashed(changes.reviews))
    for release in changes.releases:
        _save_release(connection, event, release)
    add("release_decisions", (vars(d) for d in changes.release_decisions))
    add("verification_locks", (vars(lock) for lock in changes.locks))
    add("verification_openings", (vars(o) for o in changes.openings))


def _save_release(connection: sqlite3.Connection, event: int, release: Release) -> None:
    connection.executemany(
        "INSERT INTO release_prices VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            (
                release.id,
                p.spec_id,
                p.price_per_kg,
                p.low,
                p.high,
                p.groups,
                p.confirmed_groups,
                p.observations,
                p.note,
            )
            for p in release.prices
        ),
    )
    connection.executemany(
        "INSERT INTO release_evidence VALUES (?, ?, ?, ?, ?)",
        (
            (release.id, e.spec_id, e.observation_id, e.owner_group_id, e.price_per_kg)
            for e in release.evidence
        ),
    )
    row = {
        "id": release.id,
        "kind": release.kind,
        "rule_version": release.rule_version,
        "rules": json.dumps(release.rules.stated(), ensure_ascii=False, sort_keys=True),
        "ledger_event": release.ledger_event,
        "dataset_hash": release.dataset_hash,
        "content_hash": release.content_hash,
    }
    _insert(connection, "price_releases", event, [row])


# -- Reading -----------------------------------------------------------------------------------


def _checked(make: Callable[..., T]) -> Callable[..., T]:
    """Values outside the vocabulary only come from another program."""

    @wraps(make)
    def read(*values: Any) -> T:
        try:
            return make(*values)
        except (ValueError, TypeError, LookupError, AttributeError, RecursionError) as error:
            raise _UnreadableRow from error

    return read


@_checked
def _observation(row: sqlite3.Row) -> Observation:
    values = {name: row[name] for name in Observation.__dataclass_fields__}
    values["role"] = Role(values["role"])
    values["status"] = ReadStatus(values["status"])
    values["read_method"] = ReadMethod(values["read_method"])
    for name in ("matches_spec", "unit_explicit", "several_prices_unclear", "promo"):
        values[name] = bool(values[name])
    return Observation(**values)


def _full_release(connection: sqlite3.Connection, release_id: str) -> Release | None:
    row = connection.execute("SELECT * FROM price_releases WHERE id = ?", (release_id,)).fetchone()
    if row is None:
        return None
    prices = connection.execute(
        "SELECT * FROM release_prices WHERE release_id = ? ORDER BY spec_id", (release_id,)
    )
    evidence = connection.execute(
        "SELECT * FROM release_evidence WHERE release_id = ? ORDER BY spec_id, observation_id",
        (release_id,),
    )
    return _release(
        row,
        tuple(
            ReleasePrice(
                p["spec_id"],
                p["price_per_kg"],
                p["low"],
                p["high"],
                p["owner_groups"],
                p["confirmed_groups"],
                p["observations"],
                p["note"],
            )
            for p in prices
        ),
        tuple(
            ReleaseEvidence(
                e["spec_id"], e["observation_id"], e["owner_group_id"], e["price_per_kg"]
            )
            for e in evidence
        ),
    )


@_checked
def _release(
    row: sqlite3.Row,
    prices: tuple[ReleasePrice, ...] = (),
    evidence: tuple[ReleaseEvidence, ...] = (),
) -> Release:
    rules = json.loads(row["rules"])
    rules["assumed_findings"] = tuple(rules["assumed_findings"])
    return Release(
        row["id"],
        ReleaseKind(row["kind"]),
        row["rule_version"],
        ReleaseRules(**rules, version=row["rule_version"]),
        row["ledger_event"],
        row["dataset_hash"],
        row["content_hash"],
        prices,
        evidence,
    )


def _pages(connection: sqlite3.Connection, as_of: int) -> dict[str, dict[str, frozenset[str]]]:
    """Which hosts the prices of each source come from: those that stand, and all ever."""
    rows = Counter[tuple[str, str]]()
    for source, host, count in connection.execute(
        "SELECT source_id, page_host, count(*) FROM price_observations"
        " WHERE event_id <= ? GROUP BY source_id, page_host",
        (as_of,),
    ):
        rows[source, host] += count
    for source, host, count in connection.execute(
        "SELECT o.source_id, o.page_host, count(*) FROM observation_corrections AS c"
        " JOIN price_observations AS o ON o.id = c.observation_id"
        " WHERE c.event_id <= ? GROUP BY o.source_id, o.page_host",
        (as_of,),
    ):
        rows[source, host] -= count
    standing, every = defaultdict[str, set[str]](set), defaultdict[str, set[str]](set)
    for (source, host), count in rows.items():
        every[source].add(host)
        if count > 0:
            standing[source].add(host)
    return {
        "pages": {source: frozenset(hosts) for source, hosts in standing.items()},
        "every_page": {source: frozenset(hosts) for source, hosts in every.items()},
    }


@_checked
def _state(connection: sqlite3.Connection, as_of: int) -> LedgerState:
    def rows(table: str, order: str = "1") -> Iterator[sqlite3.Row]:
        return connection.execute(
            f"SELECT * FROM {table} WHERE event_id <= ? ORDER BY {order}", (as_of,)
        )

    def grouped(table: str, key: str, make: Callable[[sqlite3.Row], Any]) -> dict[str, Any]:
        found: dict[str, list[Any]] = defaultdict(list)
        for row in rows(table, "event_id, 1"):
            found[row[key]].append(make(row))
        return {name: tuple(items) for name, items in found.items()}

    newest = connection.execute(
        "SELECT coalesce(max(id), 0) FROM ledger_events WHERE id <= ?", (as_of,)
    ).fetchone()[0]
    owners = grouped("source_owners", "source_id", lambda r: r["owner_group_id"])
    if any(row["id"] not in owners for row in rows("sources")):
        raise LookupError("a source without an owner")
    return LedgerState(
        event=newest,
        ingredients={r["id"]: Ingredient(r["id"], r["name"]) for r in rows("ingredients")},
        specs={r["id"]: _spec(r) for r in rows("ingredient_specs")},
        restaurants={r["id"]: r["name"] for r in rows("restaurants")},
        dishes={r["id"]: MenuDish(r["id"], r["restaurant_id"], r["name"]) for r in rows("dishes")},
        dish_ingredients=tuple(
            DishIngredient(r["dish_id"], r["ingredient_id"], r["state"], r["spec_id"])
            for r in rows("dish_ingredients", "1, 2, 3")
        ),
        groups={r["id"]: _group(r) for r in rows("owner_groups")},
        sources={r["id"]: Source(r["id"], r["name"], r["host"]) for r in rows("sources")},
        owners=owners,
        checks=grouped("rights_checks", "source_id", lambda r: (r["event_id"], _check(r))),
        decisions=grouped("rights_decisions", "source_id", lambda r: (r["event_id"], _decision(r))),
        corrections={r["observation_id"]: _correction(r) for r in rows("observation_corrections")},
        reviews=grouped("observation_reviews", "observation_id", _review),
        releases={r["id"]: _release(r) for r in rows("price_releases", "event_id")},
        release_decisions=tuple(
            (
                r["event_id"],
                ReleaseDecision(
                    r["release_id"], ReleaseAction(r["action"]), r["content_hash"], r["note"]
                ),
            )
            for r in rows("release_decisions", "event_id")
        ),
        locks={
            r["id"]: (
                r["event_id"],
                VerificationLock(
                    r["id"],
                    r["release_id"],
                    r["content_hash"],
                    r["dataset_hash"],
                    r["metrics"],
                    r["locked_on"],
                ),
            )
            for r in rows("verification_locks", "event_id")
        },
        openings=tuple(
            (r["event_id"], VerificationOpening(r["lock_id"], r["observations"], r["reason"]))
            for r in rows("verification_openings", "event_id")
        ),
        **_pages(connection, as_of),
    )


def _spec(row: sqlite3.Row) -> IngredientSpec:
    return IngredientSpec(
        row["id"],
        row["ingredient_id"],
        row["label"],
        tuple(row["forms"].split()),
        row["size_low"],
        row["size_high"],
        row["size_unit"],
        row["species"],
        row["grade"],
    )


def _group(row: sqlite3.Row) -> OwnerGroup:
    return OwnerGroup(
        row["id"],
        row["name"],
        OwnerStatus(row["status"]),
        Role(row["role"]),
        RoleBasis(row["role_basis"]),
        row["evidence"],
        OwnerBasis(_basis(row)),
    )


def _basis(row: sqlite3.Row) -> str:
    """A copy made by version 1 is checked as it is, without the column that came later."""
    return str(row["basis"]) if "basis" in row.keys() else ""  # noqa: SIM118


def _check(row: sqlite3.Row) -> RightsCheck:
    return RightsCheck(
        row["source_id"],
        TermsFinding(row["finding"]),
        row["robots_status"],
        row["robots_detail"],
        row["terms_url"],
        row["terms_summary"],
        row["checked_date"],
    )


def _decision(row: sqlite3.Row) -> RightsDecision:
    return RightsDecision(
        row["source_id"],
        RightsStatus(row["status"]),
        RightsScope(row["scope"]),
        row["evidence"],
        RightsBasis(_basis(row)),
    )


def _correction(row: sqlite3.Row) -> Correction:
    return Correction(row["observation_id"], row["replacement_id"], row["reason"])


def _review(row: sqlite3.Row) -> Review:
    return Review(row["observation_id"], Verdict(row["verdict"]), row["reviewer"], row["note"])


_HASHED: dict[str, Callable[[sqlite3.Row], Any]] = {
    "ingredients": lambda r: Ingredient(r["id"], r["name"]),
    "ingredient_specs": _spec,
    "owner_groups": _group,
    "sources": lambda r: Source(r["id"], r["name"], r["host"]),
    "rights_checks": _check,
    "rights_decisions": _decision,
    "price_observations": _observation,
    "observation_corrections": _correction,
    "observation_reviews": _review,
}


def _schema(connection: sqlite3.Connection) -> list[tuple[str, ...]]:
    """Everything with a definition. SQLite's own indexes have none; its statistics tables say
    nothing about the data."""
    rows = connection.execute(
        "SELECT type, name, tbl_name, sql FROM sqlite_master WHERE sql IS NOT NULL"
        " AND NOT (type = 'table' AND name IN ('sqlite_stat1', 'sqlite_stat4'))"
        " ORDER BY type, name"
    )
    return [tuple(row) for row in rows]


def _expected_schema(connection: sqlite3.Connection) -> list[tuple[str, ...]]:
    """Of a new ledger of the same version."""
    version = connection.execute("PRAGMA user_version").fetchone()[0]
    fresh = sqlite3.connect(":memory:", isolation_level=None)
    try:
        migrate(fresh, load_migrations(MIGRATIONS)[:version], APPLICATION_ID)
        return _schema(fresh)
    finally:
        fresh.close()


def damage(connection: sqlite3.Connection) -> list[str]:
    found = [
        f"tệp hỏng: {row[0]}"
        for row in connection.execute("PRAGMA integrity_check").fetchall()
        if row[0] != "ok"
    ]
    if found:
        return found  # the rows below may not even be readable
    if _schema(connection) == _expected_schema(connection):
        return _row_damage(connection)
    found = ["cấu trúc sổ khác bản gốc: bảng hoặc quy tắc chống sửa đã bị thay"]
    with suppress(sqlite3.Error, LookupError):  # a table may be gone or have another shape
        found += _row_damage(connection)
    return found


def _finite(*values: Any) -> bool:
    return all(math.isfinite(value) for value in values if isinstance(value, float))


def _as_read(record: Any) -> bool:
    """Whether its numbers could have come through an import."""
    numbers = (value for value in vars(record).values() if isinstance(value, float))
    return all(SMALLEST <= value <= LARGEST for value in numbers)


def _row_damage(connection: sqlite3.Connection) -> list[str]:
    found = [
        f"{row[0]}: dòng trỏ tới thứ không tồn tại"
        for row in connection.execute("PRAGMA foreign_key_check").fetchall()
    ]
    found += [
        f"sources {row[0]}: không có chủ sở hữu"
        for row in connection.execute(
            "SELECT id FROM sources WHERE id NOT IN (SELECT source_id FROM source_owners)"
        )
    ]
    for table, make in _HASHED.items():
        for row in connection.execute(f"SELECT * FROM {table}"):
            try:
                record = make(row)
                intact = content_hash(record) == row["content_hash"] and _as_read(record)
                if isinstance(record, Observation):  # columns worked out from the others
                    intact = intact and (
                        record.price_per_kg,
                        record.conversion,
                        record.duplicate_key,
                        record.page_host,
                    ) == (
                        row["price_per_kg"],
                        row["conversion"],
                        row["duplicate_key"],
                        row["page_host"],
                    )
            except (_UnreadableRow, TypeError, ValueError, ArithmeticError):
                intact = False
            if not intact:
                name = row["id"] if "id" in row.keys() else row[0]  # noqa: SIM118
                found.append(f"{table} {name}: nội dung khác lúc ghi")
    names = [row[0] for row in connection.execute("SELECT id FROM price_releases ORDER BY id")]
    for name in names:
        try:
            stored = _full_release(connection, name)
            intact = stored is not None and _finite(*(e.price_per_kg for e in stored.evidence))
            intact = (
                intact
                and stored is not None
                and (
                    stored.rule_version not in (RULE_VERSION, OLDER_RULES)
                    or stored
                    == release_of(
                        stored.rules,
                        stored.ledger_event,
                        stored.dataset_hash,
                        stored.prices,
                        stored.evidence,
                    )
                )
            )
        except (_UnreadableRow, TypeError, ValueError):
            intact = False
        if not intact:
            found.append(f"price_releases {name}: nội dung khác lúc ghi")
    return found
