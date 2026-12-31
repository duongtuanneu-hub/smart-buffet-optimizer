"""Check the latest dish and record a single statement in the same transaction."""

from __future__ import annotations

from smart_buffet.modules.menu.models import Restaurant
from smart_buffet.modules.menu.ports import RestaurantUpdater, menu_access
from smart_buffet.shared.errors import ConflictError, ValidationError
from smart_buffet.shared.models import AllergenGroup, AllergenStatus, Dish, DishGroup, name_key


def record_allergen_answer(
    restaurants: RestaurantUpdater,
    restaurant_id: str,
    dish_id: str,
    group: AllergenGroup,
    answer: AllergenStatus,
    *,
    asked_name: str | None = None,
    asked_group: DishGroup | None = None,
) -> Dish:
    """One answer covers one dish and one allergen group, never more.

    `asked_name` and `asked_group` tell which dish the restaurant was asked about: the answer
    is refused when somebody has turned it into another dish since.
    """
    if answer is AllergenStatus.UNVERIFIED:
        raise ValidationError("answer", "must be what the restaurant said")

    def change(restaurant: Restaurant) -> Restaurant:
        dish = restaurant.dish(dish_id)
        if (asked_name is not None and name_key(asked_name) != name_key(dish.name)) or (
            asked_group is not None and asked_group is not dish.group
        ):
            raise ConflictError("this dish has changed since the question; ask again")
        if (
            dish.allergen_status(group) is AllergenStatus.CONTAINS
            and answer is not AllergenStatus.CONTAINS
        ):
            raise ConflictError(
                "this dish is already known to contain that allergen, so it stays excluded; "
                "check the ingredients with the restaurant again"
            )
        return restaurant.with_dish(dish.with_allergen(group, answer))

    with menu_access():
        return restaurants.update(restaurant_id, change).dish(dish_id)
