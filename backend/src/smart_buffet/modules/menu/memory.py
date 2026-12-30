"""Restaurants kept in memory: for the command line, tests, and one-request snapshots."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from threading import Lock

from smart_buffet.modules.menu.models import Restaurant
from smart_buffet.modules.menu.ports import RestaurantSummary, SummaryPage
from smart_buffet.shared.errors import ConflictError, NotFoundError
from smart_buffet.shared.models import name_key


class InMemoryRestaurants:
    def __init__(self, restaurants: Iterable[Restaurant] = ()) -> None:
        self._by_id = {restaurant.id: restaurant for restaurant in restaurants}
        self._lock = Lock()

    def summaries(self, limit: int, offset: int = 0) -> SummaryPage:
        ordered = sorted(self._by_id.values(), key=lambda r: (name_key(r.name), r.id))
        return SummaryPage(
            tuple(
                RestaurantSummary(r.id, r.name, r.is_sample, len(r.tiers), len(r.dishes))
                for r in ordered[offset : offset + limit]
            ),
            total=len(ordered),
        )

    def get(self, restaurant_id: str) -> Restaurant:
        try:
            return self._by_id[restaurant_id]
        except KeyError:
            raise NotFoundError("restaurant not found") from None

    def add(self, restaurant: Restaurant) -> None:
        with self._lock:
            taken = {name_key(r.name) for r in self._by_id.values()}
            if restaurant.id in self._by_id or name_key(restaurant.name) in taken:
                raise ConflictError("a restaurant with this id or name already exists")
            self._by_id[restaurant.id] = restaurant

    def update(self, restaurant_id: str, change: Callable[[Restaurant], Restaurant]) -> Restaurant:
        with self._lock:
            before = self.get(restaurant_id)
            changed = change(before)
            if (changed.id, changed.name, changed.is_sample) != (
                before.id,
                before.name,
                before.is_sample,
            ):
                raise ValueError("only dishes and ticket tiers can be updated")
            self._by_id[restaurant_id] = changed
            return changed
