"""Which inputs matter most? This is sensitivity, not accuracy: nothing here is compared with a
measurement. It tells which prices and portions are worth measuring first."""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field, replace
from typing import Any

from accuracy.algorithm import demo_cases
from smart_buffet.modules.optimizer.engine.domain.policy import (
    DEFAULT_POLICY,
    EatingStyle,
    EnginePolicy,
)
from smart_buffet.modules.optimizer.engine.use_cases.eligibility import Eligibility
from smart_buffet.modules.optimizer.engine.use_cases.evaluation import Evaluation, Evaluator
from smart_buffet.shared.models import Dish

CHANGES_PERCENT = (-30, -20, -10, 10, 20, 30)


def dearer(dish: Dish, percent: int) -> Dish:
    if dish.price is None:
        return dish
    amount = max(1, round(dish.price.price_per_kg * (100 + percent) / 100))
    return replace(dish, price=replace(dish.price, price_per_kg=amount))


def heavier(dish: Dish, percent: int) -> Dish:
    if dish.portion_g is None:
        return dish
    return replace(dish, portion_g=dish.portion_g * (100 + percent) / 100)


def meatier(dish: Dish, percent: int) -> Dish:
    """A larger edible share of the same weight: the stomach fills sooner for the same money."""
    return replace(dish, edible_ratio=min(1.0, dish.edible_ratio * (100 + percent) / 100))


INPUTS: dict[str, Callable[[Dish, int], Dish]] = {
    "price": dearer,
    "portion": heavier,
    "edible_share": meatier,
}


@dataclass
class Effect:
    trials: int = 0
    verdict_changes: int = 0
    smallest_change_percent: int | None = None
    largest_value_change: float = 0.0
    by_change: Counter[int] = field(default_factory=Counter)
    # The costly mistake: the app says yes and the menu is worth less than the ticket.
    favourable_trials: int = 0
    favourable_but_below_ticket: int = 0

    def add(self, percent: int, before: Evaluation, after: Evaluation) -> None:
        self.trials += 1
        if before.verdict.is_favourable:
            self.favourable_trials += 1
            self.favourable_but_below_ticket += after.value.base < after.price
        if before.value.base:
            change = abs(after.value.base / before.value.base - 1)
            self.largest_value_change = max(self.largest_value_change, change)
        if after.verdict is not before.verdict:
            self.verdict_changes += 1
            self.by_change[percent] += 1
            smallest = self.smallest_change_percent
            if smallest is None or abs(percent) < smallest:
                self.smallest_change_percent = abs(percent)

    def report(self) -> dict[str, Any]:
        return {
            "trials": self.trials,
            "verdict_changes": self.verdict_changes,
            "smallest_change_percent": self.smallest_change_percent,
            "largest_value_change": self.largest_value_change,
            "favourable_trials": self.favourable_trials,
            "favourable_but_below_ticket": self.favourable_but_below_ticket,
            "verdict_changes_by_percent": {str(p): self.by_change[p] for p in CHANGES_PERCENT},
        }


def measure(
    policy: EnginePolicy = DEFAULT_POLICY, percents: Sequence[int] = CHANGES_PERCENT
) -> dict[str, Any]:
    """Changes one input of one dish at a time, then one input of all dishes together."""
    single: dict[tuple[str, str], Effect] = {}
    together: dict[str, Effect] = {name: Effect() for name in INPUTS}
    names: dict[str, str] = {}
    situations = 0
    for case, price in demo_cases():
        # The verdict needs nothing beyond the capacity, and a shorter curve is quicker.
        evaluator = Evaluator(replace(policy, curve_max_g=case.profile.capacity_g))
        for style in EatingStyle:
            before = evaluator.evaluate(case.dishes, price, case.profile, style)
            situations += 1
            usable = before.menu.dishes(Eligibility.ELIGIBLE)
            for name, change in INPUTS.items():
                for percent in percents:
                    menu = [change(dish, percent) for dish in case.dishes]
                    after = evaluator.evaluate(menu, price, case.profile, style)
                    together[name].add(percent, before, after)
                    for dish in usable:
                        names[dish.id] = dish.name
                        changed = change(dish, percent)
                        menu = [changed if d.id == dish.id else d for d in case.dishes]
                        after = evaluator.evaluate(menu, price, case.profile, style)
                        single.setdefault((dish.id, name), Effect()).add(percent, before, after)

    ranked = sorted(
        single.items(),
        key=lambda pair: (
            -pair[1].verdict_changes / pair[1].trials,
            pair[1].smallest_change_percent or 100,
            -pair[1].largest_value_change,
            pair[0],
        ),
    )
    return {
        "label": "sensitivity, not accuracy",
        "situations": situations,
        "changes_percent": list(percents),
        "all_dishes_together": {name: effect.report() for name, effect in together.items()},
        "ranking": [
            {"dish_id": dish_id, "dish": names[dish_id], "input": name, **effect.report()}
            for (dish_id, name), effect in ranked
        ],
    }
