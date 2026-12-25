"""Restaurants, tickets, dishes and diners.

Every model is immutable and validates itself, so an instance that exists is usable.
"""

from __future__ import annotations

import math
import unicodedata
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field, replace
from datetime import date
from enum import StrEnum
from fractions import Fraction
from types import MappingProxyType

from smart_buffet.domain.errors import NotFoundError, ValidationError

MAX_NAME_LENGTH = 200
MAX_NOTE_LENGTH = 1000
MAX_PRICE = 1_000_000_000  # đồng; a technical limit, far above any real price
DEFAULT_STARS = 3


class DishGroup(StrEnum):
    CRUSTACEAN = "crustacean"
    MOLLUSC = "mollusc"
    FISH = "fish"
    MEAT = "meat"
    VEGETABLE = "vegetable"
    STARCH = "starch"
    DIMSUM = "dimsum"
    DESSERT = "dessert"


class AllergenGroup(StrEnum):
    """The 14 EU groups. A group nobody asked about counts as unverified, never as absent."""

    CRUSTACEANS = "crustaceans"
    MOLLUSCS = "molluscs"
    FISH = "fish"
    EGGS = "eggs"
    MILK = "milk"
    GLUTEN = "gluten"
    PEANUTS = "peanuts"
    SOYBEANS = "soybeans"
    NUTS = "nuts"
    SESAME = "sesame"
    CELERY = "celery"
    MUSTARD = "mustard"
    SULPHITES = "sulphites"
    LUPIN = "lupin"


class AllergenStatus(StrEnum):
    """What is known about one allergen in one dish. No value means "safe", on purpose."""

    CONTAINS = "contains"
    NOT_REPORTED = "not_reported"  # the restaurant says it is not used; cross-contact is possible
    UNVERIFIED = "unverified"  # nobody asked yet
    UNANSWERED = "unanswered"  # asked, the restaurant could not tell


class Confidence(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Provenance(StrEnum):
    """Where a number comes from (D-05)."""

    SOURCED = "sourced"
    ASSUMPTION = "assumption"
    USER = "user"


# A dish of these groups is made of the allergen itself, so no answer can say otherwise.
ALLERGEN_OF_GROUP = MappingProxyType(
    {
        DishGroup.CRUSTACEAN: AllergenGroup.CRUSTACEANS,
        DishGroup.MOLLUSC: AllergenGroup.MOLLUSCS,
        DishGroup.FISH: AllergenGroup.FISH,
    }
)


def normalize_name(name: str) -> str:
    """Name for display: Unicode NFC, single spaces, no invisible or terminal control characters."""
    visible = (
        ch for ch in name if ch.isspace() or unicodedata.category(ch) not in ("Cc", "Cf", "Cs")
    )
    return " ".join(unicodedata.normalize("NFC", "".join(visible)).split())


def name_key(name: str) -> str:
    """Name for detecting duplicates: ignores case and spacing, keeps Vietnamese accents."""
    return normalize_name(name).casefold()


def clean_text(value: object, field_name: str, max_length: int = MAX_NAME_LENGTH) -> str:
    if not isinstance(value, str):
        raise ValidationError(field_name, "must be text")
    # Normalising takes quadratic time on some texts, so an absurdly long one is refused first.
    text = normalize_name(value) if len(value) <= 4 * max_length else ""
    if not text or len(text) > max_length:
        raise ValidationError(field_name, f"must have 1 to {max_length} characters")
    return text


def _require_id(value: object, field_name: str) -> None:
    if clean_text(value, field_name) != value:
        raise ValidationError(field_name, "must be an id without invisible characters")


def _require_number(value: object, field_name: str, *, above: float, at_most: float) -> None:
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise ValidationError(field_name, "must be a number")
    if not above < value <= at_most:  # also False for NaN
        raise ValidationError(field_name, f"must be greater than {above:g} and at most {at_most:g}")


def require_int(value: object, field_name: str, *, minimum: int, maximum: int) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or not minimum <= value <= maximum:
        raise ValidationError(field_name, f"must be a whole number from {minimum} to {maximum}")


def exact(value: int | float) -> Fraction:
    """The decimal number a person typed, without binary noise: 0.28 is exactly 28/100."""
    return Fraction(str(value))


@dataclass(frozen=True, slots=True)
class PriceReference:
    """Retail price of the main ingredient, with its evidence."""

    price_per_kg: int
    provenance: Provenance
    confidence: Confidence = Confidence.LOW
    source_label: str | None = None
    source_url: str | None = None
    observed_on: date | None = None
    note: str | None = None

    def __post_init__(self) -> None:
        require_int(self.price_per_kg, "price_per_kg", minimum=1, maximum=MAX_PRICE)
        for name in ("source_label", "source_url", "note"):
            value = getattr(self, name)
            if value is not None:
                object.__setattr__(self, name, clean_text(value, name, MAX_NOTE_LENGTH))
        if self.source_url and not self.source_url.startswith(("https://", "http://")):
            raise ValidationError("source_url", "must be a web address")
        if self.provenance is Provenance.SOURCED and not self.source_label:
            raise ValidationError("source_label", "is required for a sourced price")


@dataclass(frozen=True, slots=True)
class Dish:
    """One dish of one restaurant.

    `portion_g` is the weight as bought, with shell and bone. Missing data stays None and
    is never replaced by 0. Allergens that are not listed are unverified. Read them through
    `allergen_status`, which also knows what the group itself contains.
    """

    id: str
    name: str
    group: DishGroup
    price: PriceReference | None = None
    portion_g: float | None = None
    edible_ratio: float = 1.0
    portion_provenance: Provenance = Provenance.ASSUMPTION
    allergens: Mapping[AllergenGroup, AllergenStatus] = field(default_factory=dict)
    precooked_price: PriceReference | None = None
    classification_confirmed: bool = True
    max_portions: int | None = None

    def __post_init__(self) -> None:
        _require_id(self.id, "dish.id")
        object.__setattr__(self, "name", clean_text(self.name, "dish.name"))
        object.__setattr__(self, "group", DishGroup(self.group))
        if self.portion_g is not None:
            _require_number(self.portion_g, "dish.portion_g", above=0, at_most=5000)
        _require_number(self.edible_ratio, "dish.edible_ratio", above=0, at_most=1)
        if self.max_portions is not None:
            require_int(self.max_portions, "dish.max_portions", minimum=1, maximum=100)
        statuses = {AllergenGroup(k): AllergenStatus(v) for k, v in self.allergens.items()}
        object.__setattr__(self, "allergens", MappingProxyType(statuses))

    def allergen_status(self, group: AllergenGroup) -> AllergenStatus:
        if ALLERGEN_OF_GROUP.get(self.group) is group:
            return AllergenStatus.CONTAINS
        return self.allergens.get(group, AllergenStatus.UNVERIFIED)

    @property
    def is_valued(self) -> bool:
        return self.price is not None and self.portion_g is not None

    def with_allergen(self, group: AllergenGroup, status: AllergenStatus) -> Dish:
        return replace(self, allergens={**self.allergens, group: status})

    def without_answers(self) -> Dish:
        """Forget what the restaurant said, but keep every known "contains"."""
        kept = {k: v for k, v in self.allergens.items() if v is AllergenStatus.CONTAINS}
        return replace(self, allergens=kept)


@dataclass(frozen=True, slots=True)
class TicketTier:
    """A ticket. Percentages are written as people say them: 8 means 8%."""

    id: str
    name: str
    list_price: int
    dish_ids: tuple[str, ...]
    surcharge_percent: float = 0
    tax_percent: float = 0

    def __post_init__(self) -> None:
        _require_id(self.id, "tier.id")
        object.__setattr__(self, "name", clean_text(self.name, "tier.name"))
        require_int(self.list_price, "tier.list_price", minimum=1, maximum=MAX_PRICE)
        for name in ("surcharge_percent", "tax_percent"):
            value = getattr(self, name)
            if value != 0:
                _require_number(value, f"tier.{name}", above=0, at_most=100)
        object.__setattr__(self, "dish_ids", tuple(self.dish_ids))
        if len(set(self.dish_ids)) != len(self.dish_ids):
            raise ValidationError("tier.dish_ids", "must not repeat a dish")

    @property
    def _markup(self) -> Fraction:
        return (1 + exact(self.surcharge_percent) / 100) * (1 + exact(self.tax_percent) / 100)

    @property
    def payable_price(self) -> int:
        """What the diner really pays, to the nearest đồng."""
        return math.floor(self.list_price * self._markup + Fraction(1, 2))

    def list_price_for(self, payable: float) -> int:
        """Highest advertised price whose payable price stays within `payable`."""
        return math.floor(exact(payable) / self._markup)


@dataclass(frozen=True, slots=True)
class Restaurant:
    id: str
    name: str
    dishes: tuple[Dish, ...]
    tiers: tuple[TicketTier, ...]
    is_sample: bool = False

    def __post_init__(self) -> None:
        _require_id(self.id, "restaurant.id")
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


@dataclass(frozen=True, slots=True)
class DinerProfile:
    """Who is eating. Lives in memory for one request; it is never stored.

    Everything except the capacity is left out of `repr`, so it cannot leak into a log.
    """

    capacity_g: int
    allergens: frozenset[AllergenGroup] = field(default=frozenset(), repr=False)
    avoided_dish_ids: frozenset[str] = field(default=frozenset(), repr=False)
    stars: Mapping[str, int] = field(default_factory=dict, repr=False)

    def __post_init__(self) -> None:
        require_int(self.capacity_g, "profile.capacity_g", minimum=1, maximum=10_000)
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
