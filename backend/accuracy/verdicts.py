"""Part 2: does the verdict follow the written rule, above all next to the ticket price?

"Right" here means "what the rule says for these prices and portions". Whether the diner would
really be glad to have bought the ticket is part 5, which has no data.
"""

from __future__ import annotations

import random
from collections import Counter
from fractions import Fraction
from typing import Any

from accuracy.algorithm import MAX_EXAMPLES
from accuracy.menus import random_case, valued_demo_dishes
from accuracy.reference import INSUFFICIENT, ReferenceMeal
from smart_buffet.modules.optimizer.engine.domain.policy import (
    DEFAULT_POLICY,
    EatingStyle,
    EnginePolicy,
)
from smart_buffet.modules.optimizer.engine.use_cases.evaluation import Evaluator

FAVOURABLE = ("worth_it", "leaning_worth_it")
MAX_UNCLEAR_FOR_ALL_SUBSETS = 5


def prices_near(values: tuple[Fraction, Fraction, Fraction], rng: random.Random) -> list[int]:
    """Whole prices on both sides of each threshold, a little further off, and one anywhere."""
    prices = {rng.randrange(20_000, 1_500_000)}
    for value in values:
        reached = int(value)
        prices |= {reached - 1, reached, reached + 1}
        prices |= {int(value * Fraction(share, 100)) for share in (94, 98, 102, 106)}
    return sorted(price for price in prices if price >= 1)


def distance_band(values: tuple[Fraction, Fraction, Fraction], price: int) -> str:
    nearest = min(abs(value - price) for value in values)
    if nearest <= 1:
        return "within_1_dong"
    return "within_5_percent" if nearest <= Fraction(price, 20) else "further_away"


def measure(
    seed: int,
    menus: int,
    largest: int = 5,
    evaluator: Evaluator | None = None,
    policy: EnginePolicy = DEFAULT_POLICY,
) -> dict[str, Any]:
    """Half of the menus have dishes nobody asked about, or could not answer about."""
    evaluator = evaluator or Evaluator(policy)
    rng = random.Random(f"verdicts/{seed}")  # noqa: S311 - reproducible, not secret
    demo = valued_demo_dishes()
    bands = {name: Counter[str]() for name in ("within_1_dong", "within_5_percent", "further_away")}
    kinds = {name: Counter[str]() for name in ("all_answers_known", "some_answers_missing")}
    subsets: Counter[str] = Counter()
    examples: list[dict[str, Any]] = []

    for number in range(menus):
        unclear = number % 2 == 1
        case = random_case(rng, demo, largest, unclear=unclear)
        meal = case.reference(policy)
        kind = kinds["some_answers_missing" if unclear else "all_answers_known"]
        kind["menus"] += 1
        for style in EatingStyle:
            for price in prices_near(meal.values_with(style), rng):
                expected = meal.outcome(style, price)
                result = evaluator.evaluate(
                    case.dishes, price, case.profile, style, case.assumptions
                )
                got = result.verdict.value
                counts = judge(got, expected.verdict, result.value.base, price)
                if got == expected.verdict and result.near_threshold != expected.near_threshold:
                    counts["near_threshold_flag_wrong"] += 1
                kind += counts
                bands[distance_band(expected.values, price)] += counts
                if not counts["agree"] and len(examples) < MAX_EXAMPLES:
                    found = {"style": style.value, "price": price, "got": got}
                    examples.append({**found, "expected": expected.verdict, **case.describe()})
                if unclear:
                    subsets += _subset_check(meal, style, price, got)

    return {
        "scope": {
            "menus": menus,
            "dishes_per_menu": [1, largest],
            "note": "Verdicts of one menu are not independent of each other.",
        },
        "by_kind": {name: _summary(counts) for name, counts in kinds.items()},
        "by_distance_to_threshold": {name: _summary(counts) for name, counts in bands.items()},
        "conclusive_but_a_group_of_answers_could_change_it": dict(subsets),
        "failures": sum(
            counts["verdicts"] - counts["agree"] + counts["near_threshold_flag_wrong"]
            for counts in kinds.values()
        ),
        "examples": examples,
    }


def judge(got: str, expected: str, engine_base: float, price: int) -> Counter[str]:
    """One verdict. A false positive tells someone to buy a ticket the rule does not support."""
    return Counter(
        verdicts=1,
        agree=got == expected,
        false_positive=got in FAVOURABLE and expected not in FAVOURABLE,
        false_negative=got not in (*FAVOURABLE, INSUFFICIENT) and expected in FAVOURABLE,
        favourable=got in FAVOURABLE,
        favourable_at_a_loss=got in FAVOURABLE and engine_base < price - 0.001,
        insufficient=got == INSUFFICIENT,
        insufficient_expected=expected == INSUFFICIENT,
    )


def _summary(counts: Counter[str]) -> dict[str, int]:
    names = ("menus", *judge("", "", 0, 0), "near_threshold_flag_wrong")
    return {name: counts[name] for name in names if name != "menus" or counts[name]}


def _subset_check(meal: ReferenceMeal, style: EatingStyle, price: int, got: str) -> Counter[str]:
    """How often D-59's shortcut (one dish, or all) misses what some other group would change."""
    unclear = len(meal.ids("unverified", "unanswered"))
    if got == INSUFFICIENT or not 2 <= unclear <= MAX_UNCLEAR_FOR_ALL_SUBSETS:
        return Counter()
    return Counter(verdicts=1, could_change=meal.other_answers_change_it(style, price))
