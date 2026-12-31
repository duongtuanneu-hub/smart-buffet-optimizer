"""Value and edible weight of one portion."""

from __future__ import annotations

import math
from dataclasses import dataclass
from fractions import Fraction

from smart_buffet.modules.optimizer.engine.domain.policy import EnginePolicy, Scenario
from smart_buffet.shared.models import Dish, exact


@dataclass(frozen=True, slots=True)
class Portion:
    value: float  # đồng, not rounded
    edible_g: int  # a multiple of the policy step


def round_to_step(grams: Fraction, step: int) -> int:
    """Nearest step, halves go up, never below one step.

    Not `round()`, which sends halves to the even neighbour. A 0 g portion would be free.
    """
    return max(step, math.floor(grams / step + Fraction(1, 2)) * step)


def portion_of(
    dish: Dish, scenario: Scenario, policy: EnginePolicy, *, precooked: bool = False
) -> Portion | None:
    """None when the price or the weight is unknown.

    Value counts the weight as bought; capacity is used up only by what can be eaten.
    """
    price = dish.precooked_price if precooked and dish.precooked_price else dish.price
    if price is None or dish.portion_g is None:
        return None
    factors = policy.scenarios[scenario]
    bought_g = exact(dish.portion_g) * factors.portion
    ratio = min(Fraction(1), exact(dish.edible_ratio) * factors.edible_ratio)
    return Portion(
        value=float(price.price_per_kg * factors.price * bought_g / 1000),
        edible_g=round_to_step(bought_g * ratio, policy.step_g),
    )
