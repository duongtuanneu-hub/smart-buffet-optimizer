"""Restaurants in a SQLite file.

Each operation opens its own connection and runs in one transaction, so the repository can be
used from many threads. Only this package knows SQL: moving to PostgreSQL means writing another
class with the same four methods.
"""

from __future__ import annotations

import os
import sqlite3
import threading
import time
from collections import defaultdict
from collections.abc import Callable, Iterable, Iterator
from contextlib import contextmanager
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any, Literal

from smart_buffet.application.ports import RestaurantSummary, SummaryPage
from smart_buffet.domain.errors import (
    ConflictError,
    NotFoundError,
    StorageBusyError,
    StorageError,
    ValidationError,
)
from smart_buffet.domain.models import (
    AllergenGroup,
    AllergenStatus,
    Confidence,
    Dish,
    DishGroup,
    PriceReference,
    Provenance,
    Restaurant,
    TicketTier,
    name_key,
)
from smart_buffet.infrastructure.migrations import migrate

BUSY_TIMEOUT_S = 5.0
# Closing a new file drops every lock this process has on it, so threads create one at a time.
_OPENING = threading.Lock()
_BUSY_CODES = (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED)


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


@contextmanager
def _storage_errors() -> Iterator[None]:
    try:
        yield
    except sqlite3.Error as error:
        code = getattr(error, "sqlite_errorcode", None)
        if code is not None and code & 0xFF in _BUSY_CODES:
            raise StorageBusyError("the database is busy, try again") from error
        raise StorageError("the database cannot be read or written") from error


def _use_wal(connection: sqlite3.Connection, timeout_s: float) -> None:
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


class SqliteRestaurants:
    """Use `SqliteRestaurants.open`, which creates or upgrades the file first."""

    def __init__(self, path: Path, busy_timeout_s: float = BUSY_TIMEOUT_S) -> None:
        self._uri = path.resolve().as_uri()
        self._busy_timeout_s = busy_timeout_s

    @classmethod
    def open(cls, path: Path, busy_timeout_s: float = BUSY_TIMEOUT_S) -> SqliteRestaurants:
        """Never deletes or resets an existing file."""
        with _OPENING:
            return cls._open(path, busy_timeout_s)

    @classmethod
    def _open(cls, path: Path, busy_timeout_s: float) -> SqliteRestaurants:
        try:
            path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            # A new file is empty and only its owner may read it; SQLite gives the files it adds
            # next to it the same permissions. O_EXCL: opening and closing an existing file here
            # would drop the locks this process holds on it.
            os.close(os.open(path, os.O_CREAT | os.O_EXCL | os.O_RDWR, 0o600))
        except FileExistsError:
            pass
        except OSError as error:
            raise StorageError("the database file cannot be created or opened") from error
        restaurants = cls(path, busy_timeout_s)
        with _storage_errors(), restaurants._connection() as connection:
            migrate(connection)
            _use_wal(connection, busy_timeout_s)
        return restaurants

    # -- RestaurantRepository ------------------------------------------------------------------

    def summaries(self, limit: int, offset: int = 0) -> SummaryPage:
        with self._transaction("DEFERRED") as connection:
            total = connection.execute("SELECT count(*) FROM restaurants").fetchone()[0]
            rows = connection.execute(
                """
                SELECT id, name, is_sample,
                    (SELECT count(*) FROM ticket_tiers WHERE restaurant_id = r.id) AS tier_count,
                    (SELECT count(*) FROM dishes WHERE restaurant_id = r.id) AS dish_count
                FROM restaurants AS r ORDER BY name_key, id LIMIT ? OFFSET ?
                """,
                (limit, offset),
            ).fetchall()
        items = tuple(
            RestaurantSummary(
                row["id"],
                row["name"],
                bool(row["is_sample"]),
                row["tier_count"],
                row["dish_count"],
            )
            for row in rows
        )
        return SummaryPage(items, total)

    def get(self, restaurant_id: str) -> Restaurant:
        with self._transaction("DEFERRED") as connection:
            return _load(connection, restaurant_id)

    def add(self, restaurant: Restaurant) -> None:
        with self._transaction("IMMEDIATE") as connection:
            taken = connection.execute(
                "SELECT 1 FROM restaurants WHERE id = ? OR name_key = ?",
                (restaurant.id, name_key(restaurant.name)),
            ).fetchone()
            if taken:
                raise ConflictError("a restaurant with this id or name already exists")
            connection.execute(
                "INSERT INTO restaurants (id, name, name_key, is_sample, created_at)"
                " VALUES (?, ?, ?, ?, ?)",
                (
                    restaurant.id,
                    restaurant.name,
                    name_key(restaurant.name),
                    restaurant.is_sample,
                    _now(),
                ),
            )
            _save_contents(connection, None, restaurant)

    def update(self, restaurant_id: str, change: Callable[[Restaurant], Restaurant]) -> Restaurant:
        # IMMEDIATE takes the write lock before reading: nobody can change what `change` sees.
        with self._transaction("IMMEDIATE") as connection:
            before = _load(connection, restaurant_id)
            after = change(before)
            if (after.id, after.name, after.is_sample) != (
                before.id,
                before.name,
                before.is_sample,
            ):
                raise ValueError("only dishes and ticket tiers can be updated")
            _save_contents(connection, before, after)
            return after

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
        with _storage_errors(), self._connection() as connection:
            connection.execute(f"BEGIN {kind}")
            try:
                yield connection
                connection.execute("COMMIT")
            finally:
                if connection.in_transaction:
                    connection.execute("ROLLBACK")


# -- Reading -----------------------------------------------------------------------------------


def _load(connection: sqlite3.Connection, restaurant_id: str) -> Restaurant:
    """Six queries, however long the menu is."""

    def rows(sql: str) -> list[sqlite3.Row]:
        return connection.execute(sql, (restaurant_id,)).fetchall()

    found = rows("SELECT * FROM restaurants WHERE id = ?")
    if not found:
        raise NotFoundError("restaurant not found")
    try:
        prices = {
            (row["dish_id"], row["kind"]): _price(row)
            for row in rows("SELECT * FROM dish_prices WHERE restaurant_id = ?")
        }
        allergens: dict[str, dict[AllergenGroup, AllergenStatus]] = defaultdict(dict)
        for row in rows("SELECT * FROM dish_allergens WHERE restaurant_id = ?"):
            allergens[row["dish_id"]][AllergenGroup(row["allergen"])] = AllergenStatus(
                row["status"]
            )
        served: dict[str, list[str]] = defaultdict(list)
        for row in rows("SELECT * FROM tier_dishes WHERE restaurant_id = ? ORDER BY position"):
            served[row["tier_id"]].append(row["dish_id"])
        dishes = tuple(
            Dish(
                id=row["id"],
                name=row["name"],
                group=DishGroup(row["dish_group"]),
                price=prices.get((row["id"], "standard")),
                portion_g=row["portion_g"],
                edible_ratio=row["edible_ratio"],
                portion_provenance=Provenance(row["portion_provenance"]),
                allergens=allergens[row["id"]],
                precooked_price=prices.get((row["id"], "precooked")),
                classification_confirmed=bool(row["classification_confirmed"]),
                max_portions=row["max_portions"],
            )
            for row in rows("SELECT * FROM dishes WHERE restaurant_id = ? ORDER BY position")
        )
        tiers = tuple(
            TicketTier(
                id=row["id"],
                name=row["name"],
                list_price=row["list_price"],
                dish_ids=tuple(served[row["id"]]),
                surcharge_percent=row["surcharge_percent"],
                tax_percent=row["tax_percent"],
            )
            for row in rows("SELECT * FROM ticket_tiers WHERE restaurant_id = ? ORDER BY position")
        )
        return Restaurant(
            found[0]["id"], found[0]["name"], dishes, tiers, bool(found[0]["is_sample"])
        )
    except (ValueError, ValidationError) as error:
        # Someone edited the file by hand. Better no answer than one built on a broken menu.
        raise StorageError("the database holds data that breaks the rules") from error


def _price(row: sqlite3.Row) -> PriceReference:
    observed = row["observed_on"]
    return PriceReference(
        price_per_kg=row["price_per_kg"],
        provenance=Provenance(row["provenance"]),
        confidence=Confidence(row["confidence"]),
        source_label=row["source_label"],
        source_url=row["source_url"],
        observed_on=None if observed is None else date.fromisoformat(observed),
        note=row["note"],
    )


# -- Writing -----------------------------------------------------------------------------------


def _save_contents(
    connection: sqlite3.Connection, before: Restaurant | None, after: Restaurant
) -> None:
    """Write only what changed. Removals first, so that a freed name can be used again."""
    old_dishes = {} if before is None else {d.id: (i, d) for i, d in enumerate(before.dishes)}
    old_tiers = {} if before is None else {t.id: (i, t) for i, t in enumerate(before.tiers)}
    key = after.id
    _delete(connection, "ticket_tiers", key, old_tiers.keys() - {t.id for t in after.tiers})
    _delete(connection, "dishes", key, old_dishes.keys() - {d.id for d in after.dishes})
    for position, dish in enumerate(after.dishes):
        if old_dishes.get(dish.id) != (position, dish):
            _save_dish(connection, key, position, dish)
    for position, tier in enumerate(after.tiers):
        if old_tiers.get(tier.id) != (position, tier):
            _save_tier(connection, key, position, tier)


def _delete(
    connection: sqlite3.Connection,
    table: Literal["ticket_tiers", "dishes"],
    restaurant_id: str,
    ids: Iterable[str],
) -> None:
    connection.executemany(
        f"DELETE FROM {table} WHERE restaurant_id = ? AND id = ?",
        [(restaurant_id, i) for i in ids],
    )


def _save_dish(
    connection: sqlite3.Connection, restaurant_id: str, position: int, dish: Dish
) -> None:
    _upsert(
        connection,
        "dishes",
        {
            "restaurant_id": restaurant_id,
            "id": dish.id,
            "position": position,
            "name": dish.name,
            "name_key": name_key(dish.name),
            "dish_group": dish.group.value,
            "classification_confirmed": int(dish.classification_confirmed),
            "portion_g": dish.portion_g,
            "portion_provenance": dish.portion_provenance.value,
            "edible_ratio": dish.edible_ratio,
            "max_portions": dish.max_portions,
        },
    )
    owner = (restaurant_id, dish.id)
    connection.execute("DELETE FROM dish_prices WHERE restaurant_id = ? AND dish_id = ?", owner)
    connection.executemany(
        "INSERT INTO dish_prices (restaurant_id, dish_id, kind, price_per_kg, provenance,"
        " confidence, source_label, source_url, observed_on, note)"
        " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [
            (
                *owner,
                kind,
                price.price_per_kg,
                price.provenance.value,
                price.confidence.value,
                price.source_label,
                price.source_url,
                None if price.observed_on is None else price.observed_on.isoformat(),
                price.note,
            )
            for kind, price in (("standard", dish.price), ("precooked", dish.precooked_price))
            if price is not None
        ],
    )
    known = {g: s for g, s in dish.allergens.items() if s is not AllergenStatus.UNVERIFIED}
    connection.executemany(
        "DELETE FROM dish_allergens WHERE restaurant_id = ? AND dish_id = ? AND allergen = ?",
        [(*owner, group.value) for group in AllergenGroup if group not in known],
    )
    # An unchanged answer keeps its date.
    connection.executemany(
        "INSERT INTO dish_allergens (restaurant_id, dish_id, allergen, status, recorded_at)"
        " VALUES (?, ?, ?, ?, ?) ON CONFLICT (restaurant_id, dish_id, allergen) DO UPDATE"
        " SET status = excluded.status, recorded_at = excluded.recorded_at"
        " WHERE status <> excluded.status",
        [(*owner, group.value, status.value, _now()) for group, status in known.items()],
    )


def _save_tier(
    connection: sqlite3.Connection, restaurant_id: str, position: int, tier: TicketTier
) -> None:
    _upsert(
        connection,
        "ticket_tiers",
        {
            "restaurant_id": restaurant_id,
            "id": tier.id,
            "position": position,
            "name": tier.name,
            "name_key": name_key(tier.name),
            "list_price": tier.list_price,
            "surcharge_percent": tier.surcharge_percent,
            "tax_percent": tier.tax_percent,
        },
    )
    connection.execute(
        "DELETE FROM tier_dishes WHERE restaurant_id = ? AND tier_id = ?", (restaurant_id, tier.id)
    )
    connection.executemany(
        "INSERT INTO tier_dishes (restaurant_id, tier_id, dish_id, position) VALUES (?, ?, ?, ?)",
        [(restaurant_id, tier.id, dish_id, i) for i, dish_id in enumerate(tier.dish_ids)],
    )


def _upsert(connection: sqlite3.Connection, table: str, values: dict[str, Any]) -> None:
    """Column and table names come from this module, never from input.

    Not INSERT OR REPLACE: that deletes the old row first, and its prices and answers with it.
    """
    columns = ", ".join(values)
    marks = ", ".join("?" for _ in values)
    changes = ", ".join(f"{c} = excluded.{c}" for c in values if c not in ("restaurant_id", "id"))
    connection.execute(
        f"INSERT INTO {table} ({columns}) VALUES ({marks})"
        f" ON CONFLICT (restaurant_id, id) DO UPDATE SET {changes}",
        tuple(values.values()),
    )
