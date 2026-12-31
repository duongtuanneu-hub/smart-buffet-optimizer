"""What the application needs from the outside world."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Protocol

from smart_buffet.modules.menu.models import Restaurant
from smart_buffet.shared.errors import StorageBusyError


@dataclass(frozen=True, slots=True)
class RestaurantSummary:
    id: str
    name: str
    is_sample: bool
    tier_count: int
    dish_count: int


@dataclass(frozen=True, slots=True)
class SummaryPage:
    items: tuple[RestaurantSummary, ...]
    total: int


@contextmanager
def menu_access() -> Iterator[None]:
    """Adapt a storage timeout without copying the driver's diagnostic."""
    try:
        yield
    except TimeoutError:
        raise StorageBusyError("the database is busy, try again") from None


class RestaurantReader(Protocol):
    """Read one immutable restaurant, including every tier and its dishes."""

    def get(self, restaurant_id: str) -> Restaurant:
        """Raises NotFoundError."""
        ...


class RestaurantUpdater(Protocol):
    """Apply a change atomically, using the current menu under the write lock."""

    def update(self, restaurant_id: str, change: Callable[[Restaurant], Restaurant]) -> Restaurant:
        """Read, change and write as one step, so two edits at once cannot undo each other.

        When `change` raises, nothing is written.
        """
        ...


class RestaurantRepository(RestaurantReader, RestaurantUpdater, Protocol):
    """Storage of restaurants. Diner profiles never go through here."""

    def summaries(self, limit: int, offset: int = 0) -> SummaryPage:
        """One page, ordered by name, without loading the menus."""
        ...

    def add(self, restaurant: Restaurant) -> None:
        """Raises ConflictError when the id or the name is taken."""
        ...
