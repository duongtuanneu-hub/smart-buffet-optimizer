"""A second implementation of the written rules, slow and simple on purpose.

It shares only the input data types and the numbers in `policy.py` with the engine. The rules
come from docs/sprint/05_ALGORITHM_VALIDATION.md (sections 3, 5 and 10) and DECISIONS.md (D-16,
D-46, D-48, D-58, D-59). It tries every combination and calculates with exact numbers, so it can
share neither a pruning mistake nor a rounding mistake with the engine.
"""

from __future__ import annotations

import math
from collections.abc import Hashable, Iterable, Sequence
from dataclasses import dataclass, replace
from fractions import Fraction
from itertools import product
from typing import NamedTuple

from smart_buffet.modules.optimizer.engine.domain.policy import EatingStyle, EnginePolicy, Scenario
from smart_buffet.modules.optimizer.engine.domain.profile import DinerProfile
from smart_buffet.shared.models import AllergenGroup, AllergenStatus, Dish, DishGroup

# D-58, written out again here: what a dish of each group is made of, whatever anyone answers.
MADE_OF = {
    DishGroup.CRUSTACEAN: AllergenGroup.CRUSTACEANS,
    DishGroup.MOLLUSC: AllergenGroup.MOLLUSCS,
    DishGroup.FISH: AllergenGroup.FISH,
}
SCENARIOS = (Scenario.LOW, Scenario.BASE, Scenario.HIGH)

USABLE, UNVERIFIED, UNANSWERED = "usable", "unverified", "unanswered"
NO_DATA, OUT = "no_data", "out"

# Fractions, or whole numbers after `whole_numbers`: exact either way, and the latter are fast.
Exact = Fraction | int
# (score, value) of the best menu; larger is better in that order.
Best = tuple[Exact, Exact]
Range = tuple[Fraction, Fraction, Fraction]


@dataclass(frozen=True)
class Choice:
    """One dish as the optimiser sees it. `scores[n]` is the score of n portions."""

    id: str
    group: Hashable
    value: Exact
    grams: int
    scores: tuple[Exact, ...]


def choice(
    dish_id: str,
    group: Hashable,
    value: Fraction,
    grams: int,
    limit: int,
    *,
    decay: Fraction = Fraction(1),
    preference: Fraction = Fraction(1),
) -> Choice:
    """The k-th portion of a dish scores value x preference x decay^(k-1)."""
    scores = tuple(
        value * preference * sum((decay**k for k in range(count)), Fraction(0))
        for count in range(limit + 1)
    )
    return Choice(dish_id, group, value, grams, scores)


def whole_numbers(choices: Sequence[Choice]) -> tuple[list[Choice], int]:
    """The same dishes with every amount multiplied by the returned scale."""
    scale = math.lcm(*(Fraction(x).denominator for c in choices for x in (c.value, *c.scores)))
    scaled = [
        replace(c, value=int(c.value * scale), scores=tuple(int(s * scale) for s in c.scores))
        for c in choices
    ]
    return scaled, scale


class Combination(NamedTuple):
    grams: int
    floor_grams: int
    score: Exact
    value: Exact
    used: frozenset[str]


def every_combination(
    choices: Sequence[Choice], reach_g: int, group_cap: int | None, floor_group: Hashable = None
) -> list[Combination]:
    """All menus within the group cap and `reach_g`. Nothing is dropped for being worth less."""
    groups: dict[Hashable, list[Choice]] = {}
    for one in choices:
        groups.setdefault(one.group, []).append(one)
    found = [Combination(0, 0, 0, 0, frozenset())]
    for group, members in groups.items():
        inside = _within_group(members, reach_g if group_cap is None else group_cap)
        found = [
            Combination(
                left.grams + grams,
                left.floor_grams + (grams if group == floor_group else 0),
                left.score + score,
                left.value + value,
                left.used | used,
            )
            for left in found
            for grams, score, value, used in inside
            if left.grams + grams <= reach_g
        ]
    return found


def _within_group(
    members: Sequence[Choice], cap: int
) -> list[tuple[int, Exact, Exact, frozenset[str]]]:
    found = []
    for counts in product(*(range(len(one.scores)) for one in members)):
        chosen = [(one, n) for one, n in zip(members, counts, strict=True) if n]
        grams = sum(one.grams * n for one, n in chosen)
        if grams <= cap:
            score = sum(one.scores[n] for one, n in chosen)
            value = sum(one.value * n for one, n in chosen)
            found.append((grams, score, value, frozenset(one.id for one, _ in chosen)))
    return found


def _running_best(by_grams: dict[int, Best], reach_g: int, step: int) -> list[Best | None]:
    """Best menu at every capacity 0, step, 2*step..., from the best one at each exact weight."""
    curve: list[Best | None] = []
    best: Best | None = None
    waiting = sorted(by_grams, reverse=True)
    for capacity in range(0, reach_g + 1, step):
        while waiting and waiting[-1] <= capacity:
            here = by_grams[waiting.pop()]
            best = here if best is None else max(best, here)
        curve.append(best)
    return curve


def best_curve(
    combinations: Iterable[Combination],
    reach_g: int,
    step: int,
    floor: int = 0,
    allowed: frozenset[str] | None = None,
) -> list[Best | None]:
    """None where no menu satisfies the floor. `allowed` limits which dishes may be used."""
    by_grams: dict[int, Best] = {}
    for one in combinations:
        if one.floor_grams >= floor and (allowed is None or one.used <= allowed):
            here = (one.score, one.value)
            if one.grams not in by_grams or here > by_grams[one.grams]:
                by_grams[one.grams] = here
    return _running_best(by_grams, reach_g, step)


def best_curve_by_group(
    choices: Sequence[Choice],
    reach_g: int,
    step: int,
    group_cap: int,
    floor_group: Hashable,
    floor: int = 0,
) -> list[Best | None]:
    """The same answer for menus too long to try every combination of the whole menu.

    Every combination inside a group is still tried. Groups only share the total weight, so the
    best menu of a given weight takes the best of each group for the weight that group gets.
    """
    groups: dict[Hashable, list[Choice]] = {floor_group: []} if floor else {}
    for one in choices:
        groups.setdefault(one.group, []).append(one)
    total: dict[int, Best] = {0: (0, 0)}
    for group, members in groups.items():
        inside: dict[int, Best] = {}
        for grams, score, value, _ in _within_group(members, group_cap):
            if group == floor_group and grams < floor:
                continue
            if grams not in inside or (score, value) > inside[grams]:
                inside[grams] = (score, value)
        merged: dict[int, Best] = {}
        for grams, (score, value) in total.items():
            for more, (gained, added) in inside.items():
                if (weight := grams + more) <= reach_g:
                    here = (score + gained, value + added)
                    if weight not in merged or here > merged[weight]:
                        merged[weight] = here
        total = merged
    return _running_best(total, reach_g, step)


def status_of(dish: Dish, profile: DinerProfile) -> str:
    """D-16 and D-58: only a "not used" answer for every declared allergen lets a dish in."""
    if dish.id in profile.avoided_dish_ids:
        return OUT
    answers = [dish.allergens.get(declared) for declared in profile.allergens]
    if MADE_OF.get(dish.group) in profile.allergens or AllergenStatus.CONTAINS in answers:
        return OUT
    if not dish.classification_confirmed or dish.price is None or dish.portion_g is None:
        return NO_DATA
    if AllergenStatus.UNANSWERED in answers:
        return UNANSWERED
    if any(answer is not AllergenStatus.NOT_REPORTED for answer in answers):
        return UNVERIFIED
    return USABLE


def portion(
    dish: Dish, scenario: Scenario, policy: EnginePolicy, precooked: bool
) -> tuple[Fraction, int]:
    """(value in đồng, edible grams) of one portion, for a dish with a price and a weight."""
    price = dish.precooked_price if precooked and dish.precooked_price else dish.price
    if price is None or dish.portion_g is None:
        raise ValueError("the dish has no price or no weight")
    factors = policy.scenarios[scenario]
    bought = Fraction(str(dish.portion_g)) * factors.portion
    ratio = min(Fraction(str(dish.edible_ratio)) * factors.edible_ratio, Fraction(1))
    whole_steps, rest = divmod(bought * ratio, policy.step_g)
    steps = int(whole_steps) + (1 if 2 * rest >= policy.step_g else 0)
    return price.price_per_kg * factors.price * bought / 1000, max(1, steps) * policy.step_g


@dataclass(frozen=True)
class Curves:
    """Exact results at every capacity; index i means i steps."""

    low: list[Fraction]
    base: list[Fraction]
    high: list[Fraction]
    base_score: list[Fraction]
    floor_missed: list[bool]
    clamped: int  # capacities where low or high had to be widened to contain the base value

    def at(self, index: int) -> Range:
        return self.low[index], self.base[index], self.high[index]


def break_even(values: Sequence[Fraction], price: int, step: int) -> tuple[int | None, int | None]:
    """(first, stable), D-48: reached once, and reached from there on at every larger amount."""
    reached = [value > 0 and value >= price for value in values]
    first = next((i * step for i, ok in enumerate(reached) if ok), None)
    stable = next((i * step for i in range(len(reached)) if all(reached[i:])), None)
    return first, stable


@dataclass(frozen=True)
class Outcome:
    verdict: str
    passed: int
    values: Range
    near_threshold: bool


VERDICTS = ("not_worth_it", "leaning_not_worth_it", "leaning_worth_it", "worth_it")
INSUFFICIENT = "insufficient_data"


class ReferenceMeal:
    """Everything the rules say about one diner in front of one menu."""

    def __init__(
        self,
        dishes: Sequence[Dish],
        profile: DinerProfile,
        policy: EnginePolicy,
        *,
        precooked: bool = False,
        max_portions: int | None = None,
        reach_g: int | None = None,
    ) -> None:
        self.dishes = dishes
        self.profile = profile
        self.policy = policy
        self._precooked = precooked
        self._limit = max_portions or policy.default_max_portions
        self.reach_g = reach_g or max(policy.curve_max_g, profile.capacity_g)
        self.status = {dish.id: status_of(dish, profile) for dish in dishes}
        self.usable = self.ids(USABLE)
        self._valued = [d for d in dishes if self.status[d.id] in (USABLE, UNVERIFIED, UNANSWERED)]
        self._menus: dict[tuple[EatingStyle, Scenario], tuple[list[Combination], int]] = {}
        self._ranges: dict[tuple[EatingStyle, frozenset[str]], Range] = {}

    def ids(self, *wanted: str) -> frozenset[str]:
        return frozenset(d.id for d in self.dishes if self.status[d.id] in wanted)

    def limit_of(self, dish: Dish) -> int:
        return min(self._limit, dish.max_portions or self._limit)

    def portion(self, dish: Dish, scenario: Scenario = Scenario.BASE) -> tuple[Fraction, int]:
        return portion(dish, scenario, self.policy, self._precooked)

    def score_of(self, style: EatingStyle, counts: dict[str, int]) -> Fraction:
        """Base score of a given menu, so a menu picked by the engine can be judged."""
        found = {one.id: one for one in self._choices(style, Scenario.BASE, None)}
        return sum((Fraction(found[i].scores[n]) for i, n in counts.items()), Fraction(0))

    def _choices(
        self, style: EatingStyle, scenario: Scenario, allowed: frozenset[str] | None
    ) -> list[Choice]:
        rule = self.policy.styles[style]
        strength = Fraction(str(rule.preference_strength))
        if strength.denominator != 1:
            raise ValueError("a fractional preference strength has no exact reference")
        found = []
        for dish in self._valued:
            if allowed is not None and dish.id not in allowed:
                continue
            value, grams = self.portion(dish, scenario)
            found.append(
                choice(
                    dish.id,
                    dish.group,
                    value,
                    grams,
                    self.limit_of(dish),
                    decay=Fraction(str(rule.decay)),
                    preference=Fraction(self.profile.stars.get(dish.id, 3), 3) ** int(strength),
                )
            )
        return found

    def _combinations(
        self, style: EatingStyle, scenario: Scenario
    ) -> tuple[list[Combination], int]:
        """Every menu, unclear dishes included, and the scale of its scores and values."""
        key = (style, scenario)
        if key not in self._menus:
            choices, scale = whole_numbers(self._choices(style, scenario, None))
            cap = self.policy.group_cap_g
            menus = every_combination(choices, self.reach_g, cap, DishGroup.VEGETABLE)
            self._menus[key] = menus, scale
        return self._menus[key]

    def _best(
        self, style: EatingStyle, scenario: Scenario, by_group: bool
    ) -> tuple[list[tuple[Fraction, Fraction]], list[bool]]:
        """Without room for the vegetable minimum the style goes without it (sprint/05, 3)."""
        floor, step = self.policy.styles[style].min_vegetable_g, self.policy.step_g
        if by_group:
            choices, scale = whole_numbers(self._choices(style, scenario, self.usable))
            strict, relaxed = (
                best_curve_by_group(
                    choices,
                    self.reach_g,
                    step,
                    self.policy.group_cap_g,
                    DishGroup.VEGETABLE,
                    minimum,
                )
                for minimum in (floor, 0)
            )
        else:
            menus, scale = self._combinations(style, scenario)
            strict, relaxed = (
                best_curve(menus, self.reach_g, step, minimum, self.usable)
                for minimum in (floor, 0)
            )
        best = [one or other for one, other in zip(strict, relaxed, strict=True)]
        exact = [(Fraction(one[0], scale), Fraction(one[1], scale)) for one in best if one]
        return exact, [one is None for one in strict]

    def curves(self, style: EatingStyle, *, by_group: bool = False) -> Curves:
        low, _ = self._best(style, Scenario.LOW, by_group)
        base, missed = self._best(style, Scenario.BASE, by_group)
        high, _ = self._best(style, Scenario.HIGH, by_group)
        triples = [(a[1], b[1], c[1]) for a, b, c in zip(low, base, high, strict=True)]
        return Curves(
            low=[min(a, b) for a, b, _ in triples],
            base=[b for _, b, _ in triples],
            high=[max(b, c) for _, b, c in triples],
            base_score=[one[0] for one in base],
            floor_missed=missed,
            clamped=sum(a > b or b > c for a, b, c in triples),
        )

    def _fitting(
        self, style: EatingStyle, scenario: Scenario, allowed: frozenset[str]
    ) -> tuple[list[Combination], int]:
        """Menus the diner can eat that meet the vegetable minimum, or all if none does."""
        menus, scale = self._combinations(style, scenario)
        capacity, floor = self.profile.capacity_g, self.policy.styles[style].min_vegetable_g
        fitting = [one for one in menus if one.grams <= capacity and one.used <= allowed]
        return [one for one in fitting if one.floor_grams >= floor] or fitting, scale

    def values_with(self, style: EatingStyle, extra: frozenset[str] = frozenset()) -> Range:
        """Low, base and high value at the diner's capacity, if `extra` dishes were usable too."""
        allowed = self.usable | extra
        if (style, allowed) not in self._ranges:
            values = []
            for scenario in SCENARIOS:
                menus, scale = self._fitting(style, scenario, allowed)
                values.append(Fraction(max((one.score, one.value) for one in menus)[1], scale))
            low, base, high = values
            self._ranges[style, allowed] = (min(low, base), base, max(high, base))
        return self._ranges[style, allowed]

    def tied_menus(self, style: EatingStyle) -> int:
        """How many base menus share the best score and value, at any weight that fits."""
        menus, _ = self._fitting(style, Scenario.BASE, self.usable)
        top = max((one.score, one.value) for one in menus)
        return sum((one.score, one.value) == top for one in menus)

    def passed(self, style: EatingStyle, price: int, extra: frozenset[str] = frozenset()) -> int:
        return sum(value >= price for value in self.values_with(style, extra))

    def outcome(self, style: EatingStyle, price: int) -> Outcome:
        values, passed = self.values_with(style), self.passed(style, price)
        blocked = (
            not self.dishes
            or self._answers_matter(style, price, passed)
            or (passed < 3 and self._too_little_data())
        )
        tolerance = Fraction(str(self.policy.near_threshold)) * price
        near = not blocked and any(abs(value - price) <= tolerance for value in values)
        return Outcome(INSUFFICIENT if blocked else VERDICTS[passed], passed, values, near)

    def _answers_matter(self, style: EatingStyle, price: int, passed: int) -> bool:
        """D-59: each unclear dish alone, all of a kind, and all of them. Not every subset."""
        asked, silent = self.ids(UNVERIFIED), self.ids(UNANSWERED)
        tries = {asked, silent, asked | silent, *(frozenset({i}) for i in asked | silent)}
        return any(self.passed(style, price, extra) != passed for extra in tries if extra)

    def _too_little_data(self) -> bool:
        """P-17: 70% of the dishes valued and 80% of the capacity filled. It must also hold when
        every unclear dish turns out to contain the allergen (D-59)."""
        missing = len(self.ids(NO_DATA))
        if not missing:
            return False
        if len(self.usable) < self.policy.min_valued_share * (len(self.usable) + missing):
            return True
        menus, _ = self._combinations(EatingStyle.MAX_VALUE, Scenario.BASE)
        capacity = self.profile.capacity_g
        filled = max(m.grams for m in menus if m.grams <= capacity and m.used <= self.usable)
        return filled < self.policy.min_filled_share * capacity

    def other_answers_change_it(self, style: EatingStyle, price: int) -> bool:
        """Is there any group of unclear dishes that would move the verdict once confirmed?

        The rule does not promise to look (D-59), so this measures a known limit, not an error.
        """
        unclear = sorted(self.ids(UNVERIFIED, UNANSWERED))
        passed = self.passed(style, price)
        for taken in product((False, True), repeat=len(unclear)):
            extra = frozenset(i for i, wanted in zip(unclear, taken, strict=True) if wanted)
            if self.passed(style, price, extra) != passed:
                return True
        return False
