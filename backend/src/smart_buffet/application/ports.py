"""What the application needs from the outside world."""

from __future__ import annotations

from typing import Protocol

from smart_buffet.domain.models import Restaurant


class RestaurantRepository(Protocol):
    """Storage of restaurants. Diner profiles never go through here."""

    def list(self) -> tuple[Restaurant, ...]: ...

    def get(self, restaurant_id: str) -> Restaurant:
        """Raises NotFoundError."""
        ...

    def save(self, restaurant: Restaurant) -> None: ...
