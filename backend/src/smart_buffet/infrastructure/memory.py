"""Restaurants kept in memory. The database is not chosen yet (P-09)."""

from __future__ import annotations

from collections.abc import Iterable

from smart_buffet.domain.errors import NotFoundError
from smart_buffet.domain.models import Restaurant


class InMemoryRestaurants:
    def __init__(self, restaurants: Iterable[Restaurant] = ()) -> None:
        self._by_id = {restaurant.id: restaurant for restaurant in restaurants}

    def list(self) -> tuple[Restaurant, ...]:
        return tuple(self._by_id.values())

    def get(self, restaurant_id: str) -> Restaurant:
        try:
            return self._by_id[restaurant_id]
        except KeyError:
            raise NotFoundError("restaurant not found") from None

    def save(self, restaurant: Restaurant) -> None:
        self._by_id[restaurant.id] = restaurant
