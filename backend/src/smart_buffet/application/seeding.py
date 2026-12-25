"""Puts ready-made restaurants into an empty or existing store."""

from __future__ import annotations

from collections.abc import Iterable

from smart_buffet.application.ports import RestaurantRepository
from smart_buffet.domain.errors import ConflictError
from smart_buffet.domain.models import Restaurant


def seed(repository: RestaurantRepository, restaurants: Iterable[Restaurant]) -> int:
    """Add those that are missing. One that exists is left as the user edited it."""
    added = 0
    for restaurant in restaurants:
        try:
            repository.add(restaurant)
        except ConflictError:
            continue
        added += 1
    return added
