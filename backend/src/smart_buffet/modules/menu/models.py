"""One restaurant owns its menu and tier membership."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, replace

from smart_buffet.shared.errors import NotFoundError, ValidationError
from smart_buffet.shared.models import Dish, TicketTier, clean_text, name_key, require_id


@dataclass(frozen=True, slots=True)
class Restaurant:
    id: str
    name: str
    dishes: tuple[Dish, ...]
    tiers: tuple[TicketTier, ...]
    is_sample: bool = False

    def __post_init__(self) -> None:
        require_id(self.id, "restaurant.id")
        object.__setattr__(self, "name", clean_text(self.name, "restaurant.name"))
        object.__setattr__(self, "dishes", tuple(self.dishes))
        object.__setattr__(self, "tiers", tuple(self.tiers))
        ids = {dish.id for dish in self.dishes}
        if len(ids) != len(self.dishes):
            raise ValidationError("restaurant.dishes", "must not repeat an id")
        if len({name_key(dish.name) for dish in self.dishes}) != len(self.dishes):
            raise ValidationError("restaurant.dishes", "must not repeat a name")
        if len({tier.id for tier in self.tiers}) != len(self.tiers):
            raise ValidationError("restaurant.tiers", "must not repeat an id")
        if len({name_key(tier.name) for tier in self.tiers}) != len(self.tiers):
            raise ValidationError("restaurant.tiers", "must not repeat a name")
        if any(not ids.issuperset(tier.dish_ids) for tier in self.tiers):
            raise ValidationError("tier.dish_ids", "must only list dishes of this restaurant")

    def dish(self, dish_id: str) -> Dish:
        for dish in self.dishes:
            if dish.id == dish_id:
                return dish
        raise NotFoundError("dish not found")

    def tier(self, tier_id: str) -> TicketTier:
        for tier in self.tiers:
            if tier.id == tier_id:
                return tier
        raise NotFoundError("ticket tier not found")

    def menu(self, tier: TicketTier) -> tuple[Dish, ...]:
        """Dishes of a tier, in menu order."""
        wanted = set(tier.dish_ids)
        return tuple(dish for dish in self.dishes if dish.id in wanted)

    def with_dish(self, changed: Dish) -> Restaurant:
        self.dish(changed.id)
        return replace(
            self, dishes=tuple(changed if d.id == changed.id else d for d in self.dishes)
        )

    def without_dish(self, dish_id: str) -> Restaurant:
        self.dish(dish_id)
        return replace(
            self,
            dishes=tuple(d for d in self.dishes if d.id != dish_id),
            tiers=tuple(
                replace(t, dish_ids=tuple(i for i in t.dish_ids if i != dish_id))
                for t in self.tiers
            ),
        )


def merge_duplicates(dishes: Iterable[Dish]) -> tuple[tuple[Dish, ...], tuple[Dish, ...]]:
    """Split into (first of each name, repeated ones). A dish listed twice must not count twice."""
    unique: dict[str, Dish] = {}
    repeated: list[Dish] = []
    for dish in dishes:
        if name_key(dish.name) in unique:
            repeated.append(dish)
        else:
            unique[name_key(dish.name)] = dish
    return tuple(unique.values()), tuple(repeated)
