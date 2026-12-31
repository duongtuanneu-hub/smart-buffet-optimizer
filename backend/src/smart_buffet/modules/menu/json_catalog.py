"""Reads a restaurant catalogue from JSON.

A file is untrusted input: unknown keys, wrong types and dangling ids are rejected.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date
from importlib import resources
from pathlib import Path
from typing import Any

from smart_buffet.modules.menu.models import Restaurant
from smart_buffet.shared.errors import ValidationError
from smart_buffet.shared.models import (
    MAX_NOTE_LENGTH,
    AllergenGroup,
    AllergenStatus,
    Confidence,
    Dish,
    DishGroup,
    PriceReference,
    Provenance,
    TicketTier,
    clean_text,
    require_capacity,
)

FORMAT_VERSION = 1
MAX_BYTES = 10 * 1024 * 1024


@dataclass(frozen=True, slots=True)
class SampleDiner:
    id: str
    name: str
    capacity_g: int = field(repr=False)
    allergens: frozenset[AllergenGroup] = field(repr=False)

    def __post_init__(self) -> None:
        require_capacity(self.capacity_g)


@dataclass(frozen=True, slots=True)
class Catalog:
    notice: str | None
    restaurants: tuple[Restaurant, ...]
    sample_diners: tuple[SampleDiner, ...]


def load_demo_catalog() -> Catalog:
    text = resources.files("smart_buffet").joinpath("data/demo_catalog.json").read_text("utf-8")
    return parse_catalog(text)


def load_catalog(path: Path) -> Catalog:
    with path.open("rb") as file:
        content = file.read(MAX_BYTES + 1)
    if len(content) > MAX_BYTES:
        raise ValidationError("catalog", "is larger than 10 MB")
    try:
        return parse_catalog(content.decode("utf-8"))
    except UnicodeDecodeError:
        raise ValidationError("catalog", "must be a UTF-8 file") from None


def _no_repeated_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """Plain JSON parsing keeps the last one, which could silently erase a known allergen."""
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValidationError("catalog", "must not repeat a field")
    return data


def parse_catalog(text: str) -> Catalog:
    try:
        raw = json.loads(text, object_pairs_hook=_no_repeated_keys)
    except (ValueError, RecursionError):
        raise ValidationError("catalog", "is not valid JSON") from None
    data = _take(
        raw, "catalog", {"format_version", "dishes", "restaurants"}, {"notice", "sample_diners"}
    )
    if data["format_version"] != FORMAT_VERSION:
        raise ValidationError("catalog.format_version", f"must be {FORMAT_VERSION}")
    try:
        dishes = {}
        for entry in _list(data["dishes"], "dishes"):
            dish = _dish(entry)
            if dish.id in dishes:
                raise ValidationError("dishes", "must not repeat an id")
            dishes[dish.id] = dish
        restaurants = tuple(
            _restaurant(entry, dishes) for entry in _list(data["restaurants"], "restaurants")
        )
        if len({r.id for r in restaurants}) != len(restaurants):
            raise ValidationError("restaurants", "must not repeat an id")
        diners = tuple(
            _diner(entry) for entry in _list(data.get("sample_diners", []), "sample_diners")
        )
        if len({diner.id for diner in diners}) != len(diners):
            raise ValidationError("sample_diners", "must not repeat an id")
    except ValidationError:
        raise
    except (ValueError, TypeError):
        # An enum or date that does not parse, or a value of the wrong shape.
        raise ValidationError(
            "catalog", "has a value of the wrong type or outside its list"
        ) from None
    notice = data.get("notice")
    if notice is not None:
        notice = clean_text(notice, "catalog.notice", MAX_NOTE_LENGTH)
    return Catalog(notice, restaurants, diners)


def _take(raw: Any, where: str, required: set[str], optional: set[str]) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise ValidationError(where, "must be an object")
    if missing := required - raw.keys():
        raise ValidationError(where, f"is missing {', '.join(sorted(missing))}")
    if raw.keys() - required - optional:
        raise ValidationError(where, "has an unknown field")
    return raw


def _list(raw: Any, where: str) -> list[Any]:
    if not isinstance(raw, list):
        raise ValidationError(where, "must be a list")
    return raw


def _bool(data: Mapping[str, Any], field: str, *, default: bool) -> bool:
    value = data.get(field, default)
    if not isinstance(value, bool):
        raise ValidationError(field, "must be true or false")
    return value


def _price(raw: Any) -> PriceReference | None:
    if raw is None:
        return None
    data = _take(
        raw,
        "price",
        {"price_per_kg", "provenance"},
        {"confidence", "source_label", "source_url", "observed_on", "note"},
    )
    observed = data.get("observed_on")
    return PriceReference(
        price_per_kg=data["price_per_kg"],
        provenance=Provenance(data["provenance"]),
        confidence=Confidence(data.get("confidence", Confidence.LOW)),
        source_label=data.get("source_label"),
        source_url=data.get("source_url"),
        observed_on=None if observed is None else date.fromisoformat(observed),
        note=data.get("note"),
    )


def _dish(raw: Any) -> Dish:
    data = _take(
        raw,
        "dish",
        {"id", "name", "group", "contains"},
        {
            "price",
            "precooked_price",
            "portion_g",
            "edible_ratio",
            "classification_confirmed",
            "max_portions",
        },
    )
    contains = _list(data["contains"], "dish.contains")
    return Dish(
        id=data["id"],
        name=data["name"],
        group=DishGroup(data["group"]),
        price=_price(data.get("price")),
        precooked_price=_price(data.get("precooked_price")),
        portion_g=data.get("portion_g"),
        edible_ratio=data.get("edible_ratio", 1.0),
        allergens={AllergenGroup(a): AllergenStatus.CONTAINS for a in contains},
        classification_confirmed=_bool(data, "classification_confirmed", default=True),
        max_portions=data.get("max_portions"),
    )


def _restaurant(raw: Any, library: Mapping[str, Dish]) -> Restaurant:
    data = _take(raw, "restaurant", {"id", "name", "tiers", "not_reported"}, {"is_sample"})
    tiers = tuple(_tier(entry) for entry in _list(data["tiers"], "restaurant.tiers"))
    served = {dish_id for tier in tiers for dish_id in tier.dish_ids}
    if not served <= library.keys():
        raise ValidationError("tier.dish_ids", "must only list dishes of the catalogue")
    dishes = {dish_id: dish for dish_id, dish in library.items() if dish_id in served}

    # Answers belong to a restaurant, never to the shared dish library.
    if not isinstance(data["not_reported"], dict):
        raise ValidationError("restaurant.not_reported", "must be an object")
    for name, dish_ids in data["not_reported"].items():
        group = AllergenGroup(name)
        for dish_id in _list(dish_ids, "restaurant.not_reported"):
            if dish_id not in library:
                raise ValidationError("restaurant.not_reported", "mentions an unknown dish")
            if dish_id not in dishes:
                continue
            if dishes[dish_id].allergen_status(group) is AllergenStatus.CONTAINS:
                raise ValidationError("restaurant.not_reported", "contradicts dish.contains")
            dishes[dish_id] = dishes[dish_id].with_allergen(group, AllergenStatus.NOT_REPORTED)
    return Restaurant(
        id=data["id"],
        name=data["name"],
        dishes=tuple(dishes.values()),
        tiers=tiers,
        is_sample=_bool(data, "is_sample", default=False),
    )


def _tier(raw: Any) -> TicketTier:
    data = _take(
        raw,
        "tier",
        {"id", "name", "list_price", "dish_ids"},
        {"surcharge_percent", "tax_percent"},
    )
    return TicketTier(
        id=data["id"],
        name=data["name"],
        list_price=data["list_price"],
        dish_ids=tuple(_list(data["dish_ids"], "tier.dish_ids")),
        surcharge_percent=data.get("surcharge_percent", 0),
        tax_percent=data.get("tax_percent", 0),
    )


def _diner(raw: Any) -> SampleDiner:
    data = _take(raw, "sample_diner", {"id", "name", "capacity_g", "allergens"}, set())
    allergens = frozenset(
        AllergenGroup(a) for a in _list(data["allergens"], "sample_diner.allergens")
    )
    return SampleDiner(
        id=clean_text(data["id"], "sample_diner.id"),
        name=clean_text(data["name"], "sample_diner.name"),
        capacity_g=data["capacity_g"],
        allergens=allergens,
    )
