"""Shared fixtures: the research test vectors and the demo catalogue."""

import json
import unicodedata
from pathlib import Path

from smart_buffet.modules.menu.json_catalog import load_demo_catalog
from smart_buffet.modules.optimizer.engine.domain.profile import DinerProfile
from smart_buffet.shared.models import (
    AllergenGroup,
    AllergenStatus,
    Dish,
    DishGroup,
    PriceReference,
    Provenance,
)

VECTORS_PATH = (
    Path(__file__).resolve().parents[2] / "docs/sprint/data/optimization_test_vectors.json"
)
RAW = json.loads(VECTORS_PATH.read_text("utf-8"))
VECTORS = {vector["id"]: vector for vector in RAW["vectors"]}

GROUPS = {
    "Giáp xác": DishGroup.CRUSTACEAN,
    "Nhuyễn thể": DishGroup.MOLLUSC,
    "Cá": DishGroup.FISH,
    "Thịt": DishGroup.MEAT,
    "Rau": DishGroup.VEGETABLE,
}
ALLERGEN_ANSWERS = {
    "contains": AllergenStatus.CONTAINS,
    "unconfirmed": AllergenStatus.UNVERIFIED,
    "confirmed": AllergenStatus.NOT_REPORTED,
    "unknown_answer": AllergenStatus.UNANSWERED,
}
# The vectors do not name the allergen. Milk is one that no dish group contains by nature.
DECLARED = AllergenGroup.MILK

CATALOG = load_demo_catalog()
SAMPLE = CATALOG.restaurants[0]
NOT_ASKED = CATALOG.restaurants[1]


def fixture_dishes(name, patch=None):
    """(dishes, avoided ids, stars) of a research fixture, with a vector's patch applied."""
    dishes, avoided, stars = [], set(), {}
    for original in RAW["fixtures"][name]:
        raw = {**original, **(patch or {}).get(original["id"], {})}
        price = raw["price_per_kg"]
        # In the vectors, no allergen field means the diner declared nothing relevant.
        answer = ALLERGEN_ANSWERS[raw.get("allergen", "confirmed")]
        dishes.append(
            Dish(
                id=raw["id"],
                name=raw["id"],
                group=GROUPS[unicodedata.normalize("NFC", raw["group"])],
                price=None if price is None else PriceReference(price, Provenance.ASSUMPTION),
                portion_g=raw["portion_g"],
                edible_ratio=raw["edible_ratio"],
                max_portions=raw["max_portions"],
                allergens={DECLARED: answer},
            )
        )
        stars[raw["id"]] = raw["stars"]
        if raw.get("not_eat"):
            avoided.add(raw["id"])
    return tuple(dishes), frozenset(avoided), stars


def rounded(value_range):
    return [round(value) for value in value_range]


def diner(capacity_g=450, *allergens, **kwargs):
    return DinerProfile(capacity_g, frozenset(allergens), **kwargs)


def menu_of(tier_id, restaurant=SAMPLE):
    tier = restaurant.tier(tier_id)
    return restaurant.menu(tier), tier.payable_price
