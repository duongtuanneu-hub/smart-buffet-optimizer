"""Part 1: does the engine find the best menu, and does it keep the rules?"""

from __future__ import annotations

import json
import random
from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field, replace
from fractions import Fraction
from itertools import pairwise
from pathlib import Path
from typing import Any

from accuracy.menus import Case, random_case, valued_demo_dishes
from accuracy.reference import (
    Curves,
    ReferenceMeal,
    best_curve,
    break_even,
    choice,
    every_combination,
)
from smart_buffet.modules.menu.json_catalog import load_demo_catalog
from smart_buffet.modules.menu.memory import InMemoryRestaurants
from smart_buffet.modules.menu.models import Restaurant
from smart_buffet.modules.optimizer.engine.domain.policy import (
    DEFAULT_POLICY,
    EatingStyle,
    EnginePolicy,
)
from smart_buffet.modules.optimizer.engine.domain.profile import DinerProfile
from smart_buffet.modules.optimizer.engine.use_cases.evaluation import (
    Evaluation,
    Evaluator,
    MealAssumptions,
)
from smart_buffet.modules.optimizer.service import Changes, TicketAdvisor, TicketRequest
from smart_buffet.shared.models import TicketTier

TOLERANCE = Fraction(1, 1000)  # đồng; the engine adds floats, the reference adds exact numbers
MAX_EXAMPLES = 3
VECTORS = Path(__file__).resolve().parents[2] / "docs/sprint/data/optimization_test_vectors.json"


@dataclass
class Tally:
    """Counts of checks and failures by name, with a few failures kept whole."""

    checks: Counter[str] = field(default_factory=Counter)
    failures: Counter[str] = field(default_factory=Counter)
    examples: list[dict[str, Any]] = field(default_factory=list)

    def check(self, name: str, ok: bool, case: Case | None = None, **detail: Any) -> None:
        self.check_many(name, 1, 0 if ok else 1, case, **detail)

    def check_many(
        self, name: str, count: int, wrong: int, case: Case | None = None, **detail: Any
    ) -> None:
        self.checks[name] += count
        self.failures[name] += wrong
        if wrong and len(self.examples) < MAX_EXAMPLES:
            example = {} if case is None else case.describe()
            self.examples.append({"check": name, **detail, **example})

    def report(self) -> dict[str, Any]:
        return {
            "checks": {
                name: {"n": n, "failures": self.failures[name]} for name, n in self.checks.items()
            },
            "failures": sum(self.failures.values()),
            "examples": self.examples,
        }


def close(measured: float, exact: Fraction) -> bool:
    return abs(Fraction(measured) - exact) <= TOLERANCE


def check_vectors(tally: Tally) -> None:
    """The reference itself against answers worked out by hand before the engine existed."""
    kinds = {"knapsack", "edge", "tie", "balanced", "personalized"}
    for vector in json.loads(VECTORS.read_text("utf-8"))["vectors"]:
        if vector["category"] not in kinds:
            continue
        given, expected = vector["input"], vector["expected"]
        mode, floor = given["mode"], given.get("group_floor") or {}
        choices = [
            choice(
                d["id"],
                d["group"],
                Fraction(d["value_vnd"]),
                d["edible_g"],
                d["max_portions"],
                decay=Fraction(str(mode.get("r", 1))),
                preference=Fraction(d["stars"], 3) ** mode.get("s", 0),
            )
            for d in given["dishes"]
        ]
        reach = given["capacity_g"]
        menus = every_combination(choices, reach, given["group_cap_g"], floor.get("group"))
        best = best_curve(menus, reach, 5, floor.get("min_g", 0))[-1]
        if expected["feasible"]:
            ok = best is not None and (
                close(expected["optimal_score"], Fraction(best[0]))
                and best[1] == expected["retail_value_vnd"]
            )
        else:
            ok = best is None
        tally.check("reference_vs_hand_worked_vectors", ok, vector=vector["id"])


@dataclass
class Gaps:
    """How far below the optimum the engine's menus score, as a share of the optimum."""

    menus: int = 0
    below_optimum: int = 0
    largest: float = 0.0

    def add(self, best: Fraction, reached: Fraction) -> None:
        self.menus += 1
        gap = best - reached
        if gap > TOLERANCE:
            self.below_optimum += 1
            self.largest = max(self.largest, float(gap / best))


def compare_with_reference(
    tally: Tally, gaps: Gaps, result: Evaluation, meal: ReferenceMeal, truth: Curves, case: Case
) -> None:
    """One evaluation against the exhaustive answer: every capacity, the menu, the break-evens."""
    policy, style = meal.policy, result.style
    where = {"style": style.value, "price": result.price}
    for name in ("low", "base", "high"):
        measured, exact = getattr(result.curve, name), getattr(truth, name)
        wrong = [i for i, pair in enumerate(zip(measured, exact, strict=True)) if not close(*pair)]
        tally.check_many(
            "value_at_each_capacity",
            len(exact),
            len(wrong),
            case,
            **where,
            scenario=name,
            wrong_capacities_g=[i * policy.step_g for i in wrong[:5]],
        )
        first, stable = break_even(exact, result.price, policy.step_g)
        got = getattr(result.first_break_even, name)
        tally.check("first_break_even", got == first, case, **where, got=got, expected=first)
        got = getattr(result.break_even, name)
        tally.check("stable_break_even", got == stable, case, **where, got=got, expected=stable)
    check_menu(tally, gaps, result, meal, truth, case)


def check_menu(
    tally: Tally, gaps: Gaps, result: Evaluation, meal: ReferenceMeal, truth: Curves, case: Case
) -> None:
    """Weighs and values the recommended menu again with the reference's own portions."""
    policy, style = meal.policy, result.style
    where = {"style": style.value, "price": result.price}
    index = meal.profile.capacity_g // policy.step_g
    grams: Counter[str] = Counter()
    value = Fraction(0)
    for item in result.items:
        one_value, one_grams = meal.portion(item.dish)
        value += item.portions * one_value
        grams[item.dish.group.value] += item.portions * one_grams

    counts = {item.dish.id: item.portions for item in result.items}
    allowed = all(1 <= item.portions <= meal.limit_of(item.dish) for item in result.items)
    tally.check("max_portions_kept", allowed, case, **where)
    tally.check("only_usable_dishes", counts.keys() <= meal.usable, case, **where)
    tally.check("capacity_kept", grams.total() <= meal.profile.capacity_g, case, **where)
    tally.check("group_cap_kept", max(grams.values(), default=0) <= policy.group_cap_g, case)
    if floor := policy.styles[style].min_vegetable_g:
        missed = truth.floor_missed[index]
        kept = grams["vegetable"] >= floor
        tally.check("vegetable_minimum_kept_if_possible", kept or missed, case, **where)
        tally.check(
            "vegetable_warning", result.vegetable_floor_missed == (missed and bool(counts)), case
        )
    tally.check("menu_value", close(result.value.base, value), case, **where)
    if allowed and counts.keys() <= meal.usable:
        gaps.add(truth.base_score[index], meal.score_of(style, counts))


def check_invariants(
    tally: Tally, rng: random.Random, evaluator: Evaluator, case: Case, meal: ReferenceMeal
) -> None:
    """Properties that must hold whatever the right numbers are."""
    price = rng.randrange(20_000, 900_000, 1000)
    dishes, profile, assumptions = case.dishes, case.profile, case.assumptions

    best = evaluator.evaluate(dishes, price, profile, EatingStyle.MAX_VALUE, assumptions)
    for name in ("low", "base", "high"):
        curve = getattr(best.curve, name)
        grows = all(a <= b + 1e-6 for a, b in pairwise(curve))
        tally.check("max_value_grows_with_capacity", grows, case, scenario=name)

    for style in EatingStyle:
        result = evaluator.evaluate(dishes, price, profile, style, assumptions)
        cheap = evaluator.evaluate(dishes, price // 2, profile, style, assumptions)
        dear = evaluator.evaluate(dishes, price * 2, profile, style, assumptions)
        ordered = cheap.passed >= result.passed >= dear.passed
        tally.check("dearer_ticket_is_never_better", ordered, case, style=style.value)
        same = cheap.value == result.value == dear.value
        tally.check("ticket_price_leaves_value_alone", same, case, style=style.value)

        shuffled = tuple(rng.sample(dishes, len(dishes)))
        other = evaluator.evaluate(shuffled, price, profile, style, assumptions)
        same = other.verdict == result.verdict and all(
            abs(a - b) <= float(TOLERANCE) for a, b in zip(other.value, result.value, strict=True)
        )
        tally.check("dish_order_leaves_value_alone", same, case, style=style.value)
        menus = [{i.dish.id: i.portions for i in e.items} for e in (result, other)]
        if menus[0] != menus[1]:
            # Not an error by itself: with several best menus the first listed dish wins (TV-12).
            tied = meal.tied_menus(style) > 1
            tally.check("dish_order_changes_menu_only_on_a_tie", tied, case, style=style.value)

        check_what_if(tally, rng, evaluator, case, result, meal.policy)


def check_what_if(
    tally: Tally,
    rng: random.Random,
    evaluator: Evaluator,
    case: Case,
    result: Evaluation,
    policy: EnginePolicy,
) -> None:
    """What-if must agree with asking the changed question from scratch, by both its routes."""
    after = MealAssumptions(precooked=rng.random() < 0.5, max_portions=rng.randint(1, 4))
    verdict, base = evaluator.outcome_if(result, after)
    direct = evaluator.evaluate(case.dishes, result.price, case.profile, result.style, after)
    same = verdict is direct.verdict and abs(base - direct.value.base) <= float(TOLERANCE)
    tally.check("quick_what_if_equals_direct", same, case, style=result.style.value)

    ids = tuple(d.id for d in case.dishes)
    tier = TicketTier("t", "Ticket", result.price, ids)
    advisor = TicketAdvisor(
        InMemoryRestaurants((Restaurant("r", "Made up", case.dishes, (tier,)),)), evaluator
    )
    capacity, price = rng.randint(150, 800), rng.randrange(20_000, 900_000, 1000)
    style, stars = rng.choice(list(EatingStyle)), {rng.choice(ids): rng.randint(1, 5)}
    request = TicketRequest("r", "t", case.profile, result.style, case.assumptions)
    changes = Changes(capacity, price, style, after.max_portions, after.precooked, stars)
    changed = advisor.what_if(request, changes).after
    profile = replace(case.profile, capacity_g=capacity, stars={**case.profile.stars, **stars})
    exact = Case(case.dishes, profile, after).reference(policy).outcome(style, price)
    same = changed.verdict.value == exact.verdict and close(changed.value.base, exact.values[1])
    tally.check("what_if_equals_exhaustive_answer", same, case)


def demo_cases() -> Iterable[tuple[Case, int]]:
    """The full sample menus, up to 27 dishes, for every sample diner of the first restaurant."""
    catalog = load_demo_catalog()
    restaurant = catalog.restaurants[0]
    for tier in restaurant.tiers:
        for diner in catalog.sample_diners:
            profile = DinerProfile(diner.capacity_g, diner.allergens)
            case = Case(restaurant.menu(tier), profile, MealAssumptions())
            yield case, tier.payable_price


def measure(
    seed: int,
    menus: int,
    invariant_menus: int,
    largest: int = 6,
    evaluator: Evaluator | None = None,
    policy: EnginePolicy = DEFAULT_POLICY,
) -> dict[str, Any]:
    """`evaluator` is what is judged, `policy` holds the numbers the reference uses.

    They are separate so that a test can hand in a wrong engine and see it caught.
    """
    evaluator = evaluator or Evaluator(policy)
    rng = random.Random(f"algorithm/{seed}")  # noqa: S311 - reproducible, not secret
    demo = valued_demo_dishes()
    tally, gaps, clamped, points = Tally(), Gaps(), 0, 0
    check_vectors(tally)

    for number in range(menus):
        case = random_case(rng, demo, largest)
        meal = case.reference(policy)
        for style in EatingStyle:
            truth = meal.curves(style)
            clamped, points = clamped + truth.clamped, points + len(truth.base)
            price = _telling_price(rng, truth, meal.profile)
            result = evaluator.evaluate(case.dishes, price, case.profile, style, case.assumptions)
            compare_with_reference(tally, gaps, result, meal, truth, case)
            if number % 10 == 0:
                by_group = meal.curves(style, by_group=True)
                tally.check("reference_by_group_vs_all_combinations", by_group == truth, case)

    demo_menus = 0
    for case, price in demo_cases():
        meal = case.reference(policy)
        for style in EatingStyle:
            truth = meal.curves(style, by_group=True)
            result = evaluator.evaluate(case.dishes, price, case.profile, style)
            compare_with_reference(tally, gaps, result, meal, truth, case)
        demo_menus += 1

    for _ in range(invariant_menus):
        case = random_case(rng, demo, largest)
        check_invariants(tally, rng, evaluator, case, case.reference(policy))

    return {
        "scope": {
            "random_menus": menus,
            "dishes_per_random_menu": [1, largest],
            "sample_menu_and_diner_pairs": demo_menus,
            "invariant_menus": invariant_menus,
            "styles": [style.value for style in EatingStyle],
        },
        **tally.report(),
        "optimality_gap": {
            "menus": gaps.menus,
            "below_optimum": gaps.below_optimum,
            "largest_share": gaps.largest,
        },
        "range_widened_to_contain_base": {"capacities": points, "widened": clamped},
    }


def _telling_price(rng: random.Random, truth: Curves, profile: DinerProfile) -> int:
    """Often close to a value on the curve, where a break-even point is easiest to get wrong."""
    values: Sequence[Fraction] = rng.choice([truth.low, truth.base, truth.high])
    around = int(rng.choice(values)) + rng.choice([0, 0, 1, -1])
    return max(1, around if rng.random() < 0.7 else rng.randrange(20_000, 1_500_000))
