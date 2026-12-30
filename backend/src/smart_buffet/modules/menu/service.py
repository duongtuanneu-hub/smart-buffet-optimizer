"""Changes to what is stored: restaurants, ticket tiers, dishes and allergen answers (D-33)."""

from __future__ import annotations

from collections.abc import Collection, Sequence
from dataclasses import dataclass, replace
from enum import StrEnum
from uuid import uuid4

from smart_buffet.modules.menu.csv_menu import CsvMenu, parse_csv_menu
from smart_buffet.modules.menu.models import Restaurant
from smart_buffet.modules.menu.ports import RestaurantRepository, SummaryPage
from smart_buffet.shared.errors import ConflictError, ValidationError
from smart_buffet.shared.models import (
    ALLERGEN_OF_GROUP,
    AllergenGroup,
    AllergenStatus,
    Confidence,
    Dish,
    DishGroup,
    PriceReference,
    Provenance,
    TicketTier,
    clean_text,
    name_key,
)

MAX_DISHES = 500  # per restaurant; keeps one calculation bounded
MAX_TIERS = 50

# What a dish can do without. Its name, group and edible share always have a value.
ERASABLE_FIELDS = frozenset({"price_per_kg", "precooked_price_per_kg", "portion_g", "max_portions"})


@dataclass(frozen=True, slots=True)
class DishChanges:
    """None keeps the current value; `erase` names the values to make unknown on purpose."""

    name: str | None = None
    group: DishGroup | None = None
    price_per_kg: int | None = None
    precooked_price_per_kg: int | None = None
    portion_g: float | None = None
    edible_ratio: float | None = None
    max_portions: int | None = None
    tier_ids: Collection[str] | None = None  # every tier that serves the dish
    erase: frozenset[str] = frozenset()

    def __post_init__(self) -> None:
        for name in self.erase:
            if name not in ERASABLE_FIELDS:
                raise ValidationError("erase", "names a value a dish cannot do without")
            if getattr(self, name) is not None:
                raise ValidationError(name, "cannot be changed and erased at once")


class DuplicateAction(StrEnum):
    """What to do when the restaurant already has a dish of that name (D-57)."""

    REPORT = "report"
    SKIP = "skip"
    UPDATE = "update"
    CREATE = "create"


@dataclass(frozen=True, slots=True)
class DishEntry:
    """A dish to store, typed by hand or taken from a preview. None means unknown."""

    name: str
    group: DishGroup
    price_per_kg: int | None = None
    precooked_price_per_kg: int | None = None
    portion_g: float | None = None
    edible_ratio: float | None = None
    max_portions: int | None = None
    tier_ids: Collection[str] = ()
    on_duplicate: DuplicateAction = DuplicateAction.REPORT
    new_name: str | None = None  # for CREATE: two dishes of a restaurant never share a name


class ImportOutcome(StrEnum):
    CREATED = "created"
    UPDATED = "updated"
    SKIPPED = "skipped"


@dataclass(frozen=True, slots=True)
class ImportedDish:
    outcome: ImportOutcome
    dish_id: str
    changed: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class DishConflict:
    """Where an entry collides, and what `update` would do. Shown before anything is stored."""

    index: int
    existing_id: str | None  # None: it collides with an earlier entry of the same request
    existing_name: str
    would_change: tuple[str, ...] = ()
    answers_to_ask_again: tuple[AllergenGroup, ...] = ()


class DuplicateDishesError(ConflictError):
    def __init__(self, conflicts: tuple[DishConflict, ...]) -> None:
        super().__init__("some dishes already exist; choose what to do with each of them")
        self.conflicts = conflicts


def new_id() -> str:
    return uuid4().hex


def changed_dish(before: Dish, changes: DishChanges) -> Dish:
    """A new name or group may be a new recipe, so old allergen answers stop counting.

    A "contains" is kept, including the one a group implied: "Há cảo tôm" moved from shellfish to
    dimsum still has shrimp in it. That holds for a group nobody confirmed too (D-58): a needless
    warning costs a dish, a lost one can cost much more.
    """
    dish = before
    if changes.name is not None or changes.group is not None:
        dish = replace(
            dish,
            name=dish.name if changes.name is None else changes.name,
            group=dish.group if changes.group is None else changes.group,
            classification_confirmed=dish.classification_confirmed or changes.group is not None,
        )
        if name_key(dish.name) != name_key(before.name) or dish.group is not before.group:
            dish = dish.without_answers()
        implied = ALLERGEN_OF_GROUP.get(before.group)
        if implied:
            dish = dish.with_allergen(implied, AllergenStatus.CONTAINS)
    # The two prices are separate facts: changing one says nothing about the other.
    dish = replace(
        dish,
        price=_new_price(dish.price, changes.price_per_kg),
        precooked_price=_new_price(dish.precooked_price, changes.precooked_price_per_kg),
    )
    if changes.portion_g is not None and changes.portion_g != dish.portion_g:
        dish = replace(dish, portion_g=changes.portion_g, portion_provenance=Provenance.USER)
    if changes.edible_ratio is not None:
        dish = replace(dish, edible_ratio=changes.edible_ratio)
    if changes.max_portions is not None:
        dish = replace(dish, max_portions=changes.max_portions)
    if "price_per_kg" in changes.erase:
        dish = replace(dish, price=None)
    if "precooked_price_per_kg" in changes.erase:
        dish = replace(dish, precooked_price=None)
    if "portion_g" in changes.erase:
        dish = replace(dish, portion_g=None, portion_provenance=Provenance.USER)
    if "max_portions" in changes.erase:
        dish = replace(dish, max_portions=None)
    return dish


def _new_price(before: PriceReference | None, price_per_kg: int | None) -> PriceReference | None:
    """The same number keeps its source. Another number is the user's: the source never said it."""
    if price_per_kg is None or (before is not None and before.price_per_kg == price_per_kg):
        return before
    return _user_price(price_per_kg)


def _user_price(price_per_kg: int | None) -> PriceReference | None:
    if price_per_kg is None:
        return None
    return PriceReference(price_per_kg, Provenance.USER, Confidence.LOW)


def _changed_fields(before: Dish, after: Dish) -> tuple[str, ...]:
    names = {
        "name": "name",
        "group": "group",
        "classification_confirmed": "classification_confirmed",
        "price": "price_per_kg",
        "precooked_price": "precooked_price_per_kg",
        "portion_g": "portion_g",
        "edible_ratio": "edible_ratio",
        "max_portions": "max_portions",
    }
    changed = [out for name, out in names.items() if getattr(before, name) != getattr(after, name)]
    if any(before.allergen_status(g) != after.allergen_status(g) for g in AllergenGroup):
        changed.append("allergens")
    return tuple(changed)


def _with_tiers(restaurant: Restaurant, dish_id: str, tier_ids: Collection[str]) -> Restaurant:
    """Serve the dish in exactly these tiers."""

    def dish_ids(tier: TicketTier) -> tuple[str, ...]:
        if (dish_id in tier.dish_ids) == (tier.id in tier_ids):
            return tier.dish_ids
        if tier.id in tier_ids:
            return (*tier.dish_ids, dish_id)
        return tuple(other for other in tier.dish_ids if other != dish_id)

    return replace(
        restaurant, tiers=tuple(replace(t, dish_ids=dish_ids(t)) for t in restaurant.tiers)
    )


def _check_tiers(restaurant: Restaurant, tier_ids: Collection[str], field: str) -> None:
    if not {tier.id for tier in restaurant.tiers}.issuperset(tier_ids):
        raise ValidationError(field, "must only list ticket tiers of this restaurant")


class MenuEditor:
    def __init__(self, restaurants: RestaurantRepository) -> None:
        self._restaurants = restaurants

    def list_restaurants(self, limit: int, offset: int = 0) -> SummaryPage:
        return self._restaurants.summaries(limit, offset)

    def get_restaurant(self, restaurant_id: str) -> Restaurant:
        return self._restaurants.get(restaurant_id)

    @staticmethod
    def preview_csv(content: bytes) -> CsvMenu:
        return parse_csv_menu(content)

    def create_restaurant(self, name: str) -> Restaurant:
        restaurant = Restaurant(new_id(), name, dishes=(), tiers=())
        self._restaurants.add(restaurant)
        return restaurant

    def add_tier(
        self,
        restaurant_id: str,
        name: str,
        list_price: int,
        *,
        surcharge_percent: float = 0,
        tax_percent: float = 0,
        dish_ids: Sequence[str] = (),
    ) -> TicketTier:
        tier = TicketTier(
            new_id(), name, list_price, tuple(dish_ids), surcharge_percent, tax_percent
        )

        def change(restaurant: Restaurant) -> Restaurant:
            if name_key(tier.name) in {name_key(other.name) for other in restaurant.tiers}:
                raise ConflictError("this restaurant already has a ticket tier with this name")
            if len(restaurant.tiers) >= MAX_TIERS:
                raise ValidationError("tiers", f"must not be more than {MAX_TIERS}")
            return replace(restaurant, tiers=(*restaurant.tiers, tier))

        self._restaurants.update(restaurant_id, change)
        return tier

    def import_dishes(
        self, restaurant_id: str, entries: Sequence[DishEntry]
    ) -> tuple[ImportedDish, ...]:
        """All or nothing. Any collision without a decision raises DuplicateDishesError."""
        results: list[ImportedDish] = []

        def change(restaurant: Restaurant) -> Restaurant:
            restaurant, imported = _import(restaurant, entries)
            results.extend(imported)
            return restaurant

        self._restaurants.update(restaurant_id, change)
        return tuple(results)

    def update_dish(self, restaurant_id: str, dish_id: str, changes: DishChanges) -> Dish:
        def change(restaurant: Restaurant) -> Restaurant:
            dish = changed_dish(restaurant.dish(dish_id), changes)
            others = {name_key(d.name) for d in restaurant.dishes if d.id != dish_id}
            if changes.name is not None and name_key(dish.name) in others:
                raise ConflictError("this restaurant already has a dish with this name")
            restaurant = restaurant.with_dish(dish)
            if changes.tier_ids is None:
                return restaurant
            _check_tiers(restaurant, changes.tier_ids, "tier_ids")
            return _with_tiers(restaurant, dish_id, changes.tier_ids)

        return self._restaurants.update(restaurant_id, change).dish(dish_id)

    def remove_dish(self, restaurant_id: str, dish_id: str) -> None:
        self._restaurants.update(restaurant_id, lambda r: r.without_dish(dish_id))

    def record_allergen_answer(
        self,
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

        return self._restaurants.update(restaurant_id, change).dish(dish_id)


def _import(
    restaurant: Restaurant, entries: Sequence[DishEntry]
) -> tuple[Restaurant, list[ImportedDish]]:
    dishes = {dish.id: dish for dish in restaurant.dishes}
    ids = {name_key(dish.name): dish.id for dish in restaurant.dishes}
    served: dict[str, set[str]] = {dish_id: set() for dish_id in dishes}
    for tier in restaurant.tiers:
        for dish_id in tier.dish_ids:
            served[dish_id].add(tier.id)
    from_request: set[str] = set()  # dishes an earlier entry created or updated
    results: list[ImportedDish] = []
    conflicts: list[DishConflict] = []

    for index, entry in enumerate(entries):
        where = f"dishes[{index}]"
        _check_tiers(restaurant, entry.tier_ids, f"{where}.tier_ids")
        name = clean_text(entry.name, f"{where}.name")
        existing = ids.get(name_key(name))
        if existing is not None and entry.on_duplicate is DuplicateAction.CREATE:
            if entry.new_name is None:
                raise ValidationError(f"{where}.new_name", "is required to create another dish")
            name = clean_text(entry.new_name, f"{where}.new_name")
            existing = ids.get(name_key(name))

        if existing is None:
            dish = _new_dish(name, entry, where)
            dishes[dish.id], ids[name_key(name)] = dish, dish.id
            served[dish.id] = set(entry.tier_ids)
            from_request.add(dish.id)
            results.append(ImportedDish(ImportOutcome.CREATED, dish.id))
            continue
        if entry.on_duplicate is DuplicateAction.SKIP:
            results.append(ImportedDish(ImportOutcome.SKIPPED, existing))
            continue

        before = dishes[existing]
        after = _updated_dish(before, entry, where)
        changed = _changed_fields(before, after)
        if not served[existing].issuperset(entry.tier_ids):
            changed += ("tier_ids",)
        if entry.on_duplicate is DuplicateAction.UPDATE and existing not in from_request:
            dishes[existing] = after
            served[existing] |= set(entry.tier_ids)  # an import never takes a dish off a ticket
            from_request.add(existing)
            results.append(ImportedDish(ImportOutcome.UPDATED, existing, changed))
        elif existing in from_request:
            conflicts.append(DishConflict(index, None, before.name))
        else:
            answers = tuple(
                g
                for g in AllergenGroup
                if after.allergen_status(g) is AllergenStatus.UNVERIFIED
                and before.allergen_status(g) is not AllergenStatus.UNVERIFIED
            )
            conflicts.append(DishConflict(index, existing, before.name, changed, answers))

    if conflicts:
        raise DuplicateDishesError(tuple(conflicts))
    if len(dishes) > MAX_DISHES:
        raise ValidationError("dishes", f"must not be more than {MAX_DISHES} in one restaurant")
    tiers = tuple(
        replace(
            tier,
            dish_ids=(
                *tier.dish_ids,
                *(i for i in dishes if tier.id in served[i] and i not in tier.dish_ids),
            ),
        )
        for tier in restaurant.tiers
    )
    return replace(restaurant, dishes=tuple(dishes.values()), tiers=tiers), results


def _new_dish(name: str, entry: DishEntry, where: str) -> Dish:
    try:
        return Dish(
            id=new_id(),
            name=name,
            group=entry.group,
            price=_user_price(entry.price_per_kg),
            precooked_price=_user_price(entry.precooked_price_per_kg),
            portion_g=entry.portion_g,
            portion_provenance=Provenance.USER,
            edible_ratio=1.0 if entry.edible_ratio is None else entry.edible_ratio,
            max_portions=entry.max_portions,
        )
    except ValidationError as error:
        raise _located(error, where) from None


def _updated_dish(before: Dish, entry: DishEntry, where: str) -> Dish:
    try:
        return changed_dish(
            before,
            DishChanges(
                group=entry.group,
                price_per_kg=entry.price_per_kg,
                precooked_price_per_kg=entry.precooked_price_per_kg,
                portion_g=entry.portion_g,
                edible_ratio=entry.edible_ratio,
                max_portions=entry.max_portions,
            ),
        )
    except ValidationError as error:
        raise _located(error, where) from None


def _located(error: ValidationError, where: str) -> ValidationError:
    return ValidationError(f"{where}.{error.field.removeprefix('dish.')}", error.message)
