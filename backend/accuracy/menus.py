"""Seeded random menus, small enough for the exhaustive reference."""

from __future__ import annotations

import random
from collections.abc import Sequence
from dataclasses import dataclass, replace
from typing import Any

from accuracy.reference import ReferenceMeal
from smart_buffet.modules.menu.json_catalog import load_demo_catalog
from smart_buffet.modules.optimizer.engine.domain.policy import EnginePolicy
from smart_buffet.modules.optimizer.engine.domain.profile import DinerProfile
from smart_buffet.modules.optimizer.engine.use_cases.evaluation import MealAssumptions
from smart_buffet.shared.models import (
    AllergenGroup,
    AllergenStatus,
    Dish,
    DishGroup,
    PriceReference,
    Provenance,
)

DECLARED = AllergenGroup.SESAME  # no dish group is made of it, so the answers alone decide


@dataclass(frozen=True)
class Case:
    """One diner and one menu, with everything needed to run it again."""

    dishes: tuple[Dish, ...]
    profile: DinerProfile
    assumptions: MealAssumptions

    def reference(self, policy: EnginePolicy) -> ReferenceMeal:
        return ReferenceMeal(
            self.dishes,
            self.profile,
            policy,
            precooked=self.assumptions.precooked,
            max_portions=self.assumptions.max_portions,
        )

    def describe(self) -> dict[str, Any]:
        """Enough to rebuild the case by hand from a report."""
        return {
            "capacity_g": self.profile.capacity_g,
            "declared": sorted(self.profile.allergens),
            "avoided": sorted(self.profile.avoided_dish_ids),
            "stars": dict(self.profile.stars),
            "precooked": self.assumptions.precooked,
            "max_portions": self.assumptions.max_portions,
            "dishes": [
                {
                    "id": d.id,
                    "group": d.group.value,
                    "price_per_kg": d.price and d.price.price_per_kg,
                    "precooked_price_per_kg": d.precooked_price and d.precooked_price.price_per_kg,
                    "portion_g": d.portion_g,
                    "edible_ratio": d.edible_ratio,
                    "max_portions": d.max_portions,
                    "allergens": {k.value: v.value for k, v in d.allergens.items()},
                }
                for d in self.dishes
            ],
        }


def valued_demo_dishes() -> tuple[Dish, ...]:
    """Every demo dish with a price and a weight, once."""
    found = {
        dish.id: dish
        for restaurant in load_demo_catalog().restaurants
        for dish in restaurant.dishes
        if dish.is_valued and dish.classification_confirmed
    }
    return tuple(found.values())


def made_up_dish(rng: random.Random, number: int) -> Dish:
    """Wider than any real menu: portions over the group cap, tiny ones, and equal prices."""

    def price() -> PriceReference:
        amount = rng.choice([40_000, 100_000, rng.randrange(10_000, 1_300_000, 500)])
        return PriceReference(amount, Provenance.ASSUMPTION)

    group = rng.choice([*DishGroup, DishGroup.VEGETABLE, DishGroup.VEGETABLE])
    return Dish(
        id=f"d{number}",
        name=f"Dish {number}",
        group=group,
        price=price(),
        portion_g=rng.choice([4, 50, 80, rng.randint(20, 380), rng.randint(20, 380) + 0.5]),
        edible_ratio=rng.choice([1.0, 1.0, 0.28, rng.randint(20, 100) / 100]),
        precooked_price=price() if rng.random() < 0.2 else None,
        max_portions=rng.choice([None, None, 1, 2, 5]),
    )


def random_case(
    rng: random.Random, demo: Sequence[Dish], largest: int, *, unclear: bool = False
) -> Case:
    """Half of the menus come from the demo catalogue, half are made up.

    With `unclear`, the diner declares an allergen and some dishes have no answer or no weight.
    """
    size = rng.randint(1, largest)
    dishes = (
        rng.sample(list(demo), size)
        if rng.random() < 0.5
        else [made_up_dish(rng, number) for number in range(size)]
    )
    if size > 1 and rng.random() < 0.2:
        # A twin under another name: several best menus, so the tie rules are exercised.
        dishes[-1] = replace(dishes[0], id="twin", name="Twin")
    if unclear:
        free, unasked = AllergenStatus.NOT_REPORTED, AllergenStatus.UNVERIFIED
        answers = [free, free, free, unasked, AllergenStatus.UNANSWERED, AllergenStatus.CONTAINS]
        dishes = [dish.with_allergen(DECLARED, rng.choice(answers)) for dish in dishes]
        dishes = [replace(d, portion_g=None) if rng.random() < 0.1 else d for d in dishes]
    return Case(
        tuple(dishes),
        DinerProfile(
            capacity_g=rng.randint(150, 800),
            allergens=frozenset({DECLARED}) if unclear else frozenset(),
            avoided_dish_ids=frozenset(d.id for d in dishes if rng.random() < 0.05),
            stars={d.id: rng.randint(1, 5) for d in dishes if rng.random() < 0.7},
        ),
        MealAssumptions(
            precooked=rng.random() < 0.2, max_portions=rng.choice([None, None, None, 1, 2, 4])
        ),
    )
