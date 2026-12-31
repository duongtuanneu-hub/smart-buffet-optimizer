"""The profile is local to a calculation and never goes to storage."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType

from smart_buffet.shared.errors import ValidationError
from smart_buffet.shared.models import AllergenGroup, require_capacity

DEFAULT_STARS = 3


@dataclass(frozen=True, slots=True)
class DinerProfile:
    """Who is eating. Lives in memory for one request; it is never stored.

    Keep all profile fields out of `repr`.
    """

    capacity_g: int = field(repr=False)
    allergens: frozenset[AllergenGroup] = field(default=frozenset(), repr=False)
    avoided_dish_ids: frozenset[str] = field(default=frozenset(), repr=False)
    stars: Mapping[str, int] = field(default_factory=dict, repr=False)

    def __post_init__(self) -> None:
        require_capacity(self.capacity_g)
        if isinstance(self.avoided_dish_ids, str):
            raise ValidationError("profile.avoided_dish_ids", "must be a list of ids")
        try:
            allergens = frozenset(AllergenGroup(a) for a in self.allergens)
        except ValueError:
            # `from None`: the original error text would repeat health information.
            raise ValidationError("profile.allergens", "has an unknown allergen group") from None
        object.__setattr__(self, "allergens", allergens)
        object.__setattr__(self, "avoided_dish_ids", frozenset(self.avoided_dish_ids))
        for value in self.stars.values():
            if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= 5:
                raise ValidationError("profile.stars", "must be whole numbers from 1 to 5")
        object.__setattr__(self, "stars", MappingProxyType(dict(self.stars)))

    def stars_for(self, dish_id: str) -> int:
        return self.stars.get(dish_id, DEFAULT_STARS)

    @property
    def mentioned_dish_ids(self) -> frozenset[str]:
        return self.avoided_dish_ids | frozenset(self.stars)
