"""Changes to a restaurant's menu: edit, delete, record allergen answers (D-33)."""

from __future__ import annotations

from dataclasses import dataclass, replace

from smart_buffet.application.ports import RestaurantRepository
from smart_buffet.domain.errors import ConflictError, ValidationError
from smart_buffet.domain.models import (
    ALLERGEN_OF_GROUP,
    AllergenGroup,
    AllergenStatus,
    Confidence,
    Dish,
    DishGroup,
    PriceReference,
    Provenance,
    name_key,
)


@dataclass(frozen=True, slots=True)
class DishChanges:
    """None keeps the current value."""

    name: str | None = None
    group: DishGroup | None = None
    price_per_kg: int | None = None
    portion_g: float | None = None


class MenuEditor:
    def __init__(self, restaurants: RestaurantRepository) -> None:
        self._restaurants = restaurants

    def update_dish(self, restaurant_id: str, dish_id: str, changes: DishChanges) -> Dish:
        """A new name or group may be a new recipe, so old allergen answers stop counting.

        A known "contains" is kept, including the one a confirmed group implied. Which fields should do this is still open (P-32).
        """
        restaurant = self._restaurants.get(restaurant_id)
        dish = before = restaurant.dish(dish_id)
        if changes.name is not None or changes.group is not None:
            dish = replace(
                dish,
                name=dish.name if changes.name is None else changes.name,
                group=dish.group if changes.group is None else changes.group,
                classification_confirmed=dish.classification_confirmed
                or changes.group is not None,
            )
            if name_key(dish.name) != name_key(before.name) or dish.group is not before.group:
                dish = dish.without_answers()
            implied = ALLERGEN_OF_GROUP.get(before.group)
            if implied and before.classification_confirmed:
                # "Há cảo tôm" moved from shellfish to dimsum still has shrimp in it.
                dish = dish.with_allergen(implied, AllergenStatus.CONTAINS)
        if changes.price_per_kg is not None:
            price = PriceReference(changes.price_per_kg, Provenance.USER, Confidence.LOW)
            # The precooked price was collected next to the old one, so it no longer pairs with it.
            dish = replace(dish, price=price, precooked_price=None)
        if changes.portion_g is not None:
            dish = replace(
                dish, portion_g=changes.portion_g, portion_provenance=Provenance.USER
            )
        self._restaurants.save(restaurant.with_dish(dish))
        return dish

    def remove_dish(self, restaurant_id: str, dish_id: str) -> None:
        restaurant = self._restaurants.get(restaurant_id)
        self._restaurants.save(restaurant.without_dish(dish_id))

    def record_allergen_answer(
        self, restaurant_id: str, dish_id: str, group: AllergenGroup, answer: AllergenStatus
    ) -> Dish:
        """One answer covers one dish and one allergen group, never more."""
        if answer is AllergenStatus.UNVERIFIED:
            raise ValidationError("answer", "must be what the restaurant said")
        restaurant = self._restaurants.get(restaurant_id)
        dish = restaurant.dish(dish_id)
        if (
            dish.allergen_status(group) is AllergenStatus.CONTAINS
            and answer is not AllergenStatus.CONTAINS
        ):
            raise ConflictError("this dish is already known to contain that allergen")
        dish = dish.with_allergen(group, answer)
        self._restaurants.save(restaurant.with_dish(dish))
        return dish
