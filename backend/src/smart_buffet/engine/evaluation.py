"""Is the ticket worth it for this diner, in one eating style (D-46)?"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from enum import StrEnum

from smart_buffet.domain.errors import ValidationError
from smart_buffet.domain.models import (
    DEFAULT_STARS,
    MAX_PRICE,
    DinerProfile,
    Dish,
    DishGroup,
    require_int,
)
from smart_buffet.engine.eligibility import Eligibility, Menu
from smart_buffet.engine.policy import (
    DEFAULT_POLICY,
    EatingStyle,
    EnginePolicy,
    Scenario,
    StyleRule,
)
from smart_buffet.engine.portions import portion_of
from smart_buffet.engine.solver import EPSILON, Item, Plan, solve


class Verdict(StrEnum):
    WORTH_IT = "worth_it"
    LEANING_WORTH_IT = "leaning_worth_it"
    LEANING_NOT_WORTH_IT = "leaning_not_worth_it"
    NOT_WORTH_IT = "not_worth_it"
    INSUFFICIENT_DATA = "insufficient_data"

    @property
    def is_favourable(self) -> bool:
        return self in (Verdict.WORTH_IT, Verdict.LEANING_WORTH_IT)


# Index: how many of the three scenarios reach the ticket price.
VERDICT_BY_PASSED = (
    Verdict.NOT_WORTH_IT,
    Verdict.LEANING_NOT_WORTH_IT,
    Verdict.LEANING_WORTH_IT,
    Verdict.WORTH_IT,
)


class DataGap(StrEnum):
    """Why no verdict can be given yet."""

    EMPTY_MENU = "empty_menu"
    ALLERGENS_UNVERIFIED = "allergens_unverified"
    ALLERGENS_UNANSWERED = "allergens_unanswered"
    TOO_FEW_VALUED_DISHES = "too_few_valued_dishes"
    CAPACITY_NOT_FILLED = "capacity_not_filled"


@dataclass(frozen=True, slots=True)
class MealAssumptions:
    """Facts about the restaurant nobody has confirmed. What-if changes these."""

    precooked: bool = False
    max_portions: int | None = None  # None: policy default. A dish's own limit always applies

    def __post_init__(self) -> None:
        limit = self.max_portions
        if limit is not None and (
            isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 20
        ):
            raise ValidationError("max_portions", "must be a whole number from 1 to 20")


@dataclass(frozen=True, slots=True)
class ValueRange:
    low: float
    base: float
    high: float

    def __iter__(self):
        return iter((self.low, self.base, self.high))

    def passed(self, price: float) -> int:
        return sum(reaches(value, price) for value in self)


@dataclass(frozen=True, slots=True)
class BreakEven:
    """An amount of food per scenario, in grams. None: never, within the curve."""

    low: int | None
    base: int | None
    high: int | None


@dataclass(frozen=True, slots=True)
class Sensitivity:
    """Smallest change of all ingredient prices, in percent, that moves the verdict."""

    down_percent: float | None
    down_to: Verdict | None
    up_percent: float | None
    up_to: Verdict | None


@dataclass(frozen=True, slots=True)
class MenuItem:
    dish: Dish
    portions: int
    edible_g: int
    value: float


@dataclass(frozen=True, slots=True)
class ValueCurve:
    """Reference value at every capacity: index i means i * step_g grams."""

    step_g: int
    low: tuple[float, ...]
    base: tuple[float, ...]
    high: tuple[float, ...]

    def at(self, capacity_g: int) -> ValueRange:
        index = capacity_g // self.step_g
        return ValueRange(self.low[index], self.base[index], self.high[index])


@dataclass(frozen=True, slots=True)
class Evaluation:
    """Every number belongs to `style` and uses eligible dishes only."""

    style: EatingStyle
    price: int
    profile: DinerProfile
    assumptions: MealAssumptions
    menu: Menu = field(repr=False)  # tells which dishes were excluded for allergies
    verdict: Verdict
    gaps: tuple[DataGap, ...] = field(repr=False)  # tells that an allergy was declared
    near_threshold: bool
    value: ValueRange
    break_even: BreakEven  # stable: from here on the price is always reached (D-48)
    first_break_even: BreakEven  # the first time it is reached; for deeper analysis only
    sensitivity: Sensitivity
    curve: ValueCurve = field(repr=False)
    items: tuple[MenuItem, ...] = field(repr=False)
    vegetable_floor_missed: bool

    @property
    def is_conclusive(self) -> bool:
        return self.verdict is not Verdict.INSUFFICIENT_DATA

    @property
    def passed(self) -> int:
        return self.value.passed(self.price)

    @property
    def has_usable_dishes(self) -> bool:
        """When False, a value of 0 means "nothing to count", not "worth nothing"."""
        return bool(self.menu.dishes(Eligibility.ELIGIBLE))

    @property
    def margin(self) -> float:
        return self.value.base - self.price

    @property
    def edible_g(self) -> int:
        return sum(item.edible_g for item in self.items)

    @property
    def uncounted(self) -> tuple[Dish, ...]:
        """Dishes left out for lack of information, so the real value may differ."""
        return self.menu.dishes(
            Eligibility.UNVERIFIED, Eligibility.UNANSWERED, Eligibility.MISSING_DATA
        )


def reaches(value: float, price: float) -> bool:
    """Compares unrounded numbers; the margin only absorbs floating point noise."""
    return value + EPSILON >= price


def break_even_of(values: Sequence[float], price: float, step_g: int) -> int | None:
    """Smallest amount from which the price is reached at every larger amount.

    For Max Value this is also the first time the price is reached. Other styles swap dishes as
    capacity grows, so their value can touch the price and drop again (D-48).
    """
    index = len(values)
    while index > 0 and values[index - 1] > 0 and reaches(values[index - 1], price):
        index -= 1
    return index * step_g if index < len(values) else None


def first_break_even_of(values: Sequence[float], price: float, step_g: int) -> int | None:
    """Smallest amount at which the price is reached, even if a larger amount drops below it."""
    for index, value in enumerate(values):
        if value > 0 and reaches(value, price):
            return index * step_g
    return None


@dataclass(frozen=True, slots=True)
class _GapFinder:
    """Tells, for any ticket price, what still prevents a verdict."""

    value: ValueRange
    unverified: Sequence[ValueRange] = ()
    unanswered: Sequence[ValueRange] = ()
    together: ValueRange | None = None
    thin: DataGap | None = None
    empty: bool = False

    def __call__(self, price: float) -> tuple[DataGap, ...]:
        if self.empty:
            return (DataGap.EMPTY_MENU,)
        passed = self.value.passed(price)

        def matters(values: Sequence[ValueRange]) -> bool:
            # Checked at every level: outside Max Value, one more dish can also lower the value.
            return any(value.passed(price) != passed for value in values)

        gaps = []
        if matters(self.unverified):
            gaps.append(DataGap.ALLERGENS_UNVERIFIED)
        if matters(self.unanswered):
            gaps.append(DataGap.ALLERGENS_UNANSWERED)
        if not gaps and self.together is not None and matters((self.together,)):
            gaps += [DataGap.ALLERGENS_UNVERIFIED, DataGap.ALLERGENS_UNANSWERED]
        if passed < 3 and self.thin:
            gaps.append(self.thin)
        return tuple(gaps)


def sensitivity_of(
    value: ValueRange,
    price: float,
    gaps_at: Callable[[float], tuple[DataGap, ...]] = lambda price: (),
) -> Sensitivity:
    """Scaling every ingredient price by f is the same as dividing the ticket price by f, so the
    new verdict, missing data included, is the one at a ticket price on the edge of a scenario."""
    passed = value.passed(price)
    ordered = sorted(value, reverse=True)
    down = down_to = up = up_to = None

    def verdict_at(new_price: float) -> Verdict:
        if gaps_at(new_price):
            return Verdict.INSUFFICIENT_DATA
        return VERDICT_BY_PASSED[value.passed(new_price)]

    # Equal scenarios cross the price together, so the verdict may move more than one level.
    if passed > 0:
        edge = ordered[passed - 1]
        down = (price / edge - 1) * 100
        down_to = verdict_at(edge + 10 * EPSILON)
    if passed < 3 and ordered[passed] > 0:
        edge = ordered[passed]
        up = (price / edge - 1) * 100
        up_to = verdict_at(edge)
    return Sensitivity(down, down_to, up, up_to)


class Evaluator:
    """Stateless apart from its policy, so one instance can serve every request."""

    def __init__(self, policy: EnginePolicy = DEFAULT_POLICY) -> None:
        self.policy = policy

    def evaluate(
        self,
        dishes: Sequence[Dish],
        price: int,
        profile: DinerProfile,
        style: EatingStyle | None = None,
        assumptions: MealAssumptions = MealAssumptions(),
    ) -> Evaluation:
        # Fees can bring the payable price above the highest list price.
        require_int(price, "price", minimum=1, maximum=10 * MAX_PRICE)
        if len({dish.id for dish in dishes}) != len(dishes):
            raise ValidationError("dishes", "must not repeat an id")
        style = style or self.policy.default_style
        menu = Menu.for_diner(dishes, profile)
        usable = menu.dishes(Eligibility.ELIGIBLE)
        reach = max(self.policy.curve_max_g, profile.capacity_g)
        curve, plans, short = self._curve(usable, profile, style, assumptions, reach)

        value = curve.at(profile.capacity_g)
        passed = value.passed(price)
        gaps_at = self._gap_finder(menu, value, profile, style, assumptions)
        gaps = gaps_at(price)
        index = profile.capacity_g // self.policy.step_g
        scenarios = (curve.low, curve.base, curve.high)
        return Evaluation(
            style=style,
            price=price,
            profile=profile,
            assumptions=assumptions,
            menu=menu,
            verdict=Verdict.INSUFFICIENT_DATA if gaps else VERDICT_BY_PASSED[passed],
            gaps=gaps,
            near_threshold=not gaps
            and any(abs(v / price - 1) <= self.policy.near_threshold for v in value),
            value=value,
            break_even=BreakEven(*(break_even_of(v, price, curve.step_g) for v in scenarios)),
            first_break_even=BreakEven(
                *(first_break_even_of(v, price, curve.step_g) for v in scenarios)
            ),
            sensitivity=sensitivity_of(value, price, gaps_at),
            curve=curve,
            items=self._items(usable, plans[index], assumptions),
            vegetable_floor_missed=short[index] and plans[index].weight > 0,
        )

    def value_range(
        self,
        dishes: Sequence[Dish],
        profile: DinerProfile,
        style: EatingStyle,
        assumptions: MealAssumptions,
    ) -> ValueRange:
        """Value of a hypothetical menu. Callers must never show it if it uses unverified dishes."""
        curve, _, _ = self._curve(dishes, profile, style, assumptions, profile.capacity_g)
        return curve.at(profile.capacity_g)

    def value_change_if_included(self, evaluation: Evaluation, dish: Dish) -> float | None:
        """Change of the menu's base value when at least one portion of `dish` is imposed.

        None when it does not fit together with the style's own rules. It can be positive outside
        Max Value, where the style may skip a dish that is worth more money.
        """
        usable = evaluation.menu.dishes(Eligibility.ELIGIBLE)
        if dish not in usable:
            raise ValueError("the dish must be eligible for this diner")
        plans, short = self._plans(
            usable,
            evaluation.profile,
            self.policy.styles[evaluation.style],
            evaluation.assumptions,
            Scenario.BASE,
            evaluation.profile.capacity_g,
            required_id=dish.id,
        )
        plan = plans[-1]
        if plan is None or (short[-1] and not evaluation.vegetable_floor_missed):
            return None
        return plan.value - sum(item.value for item in evaluation.items)

    # -- internals ---------------------------------------------------------------------------

    def _limit(self, dish: Dish, assumptions: MealAssumptions) -> int:
        limit = assumptions.max_portions or self.policy.default_max_portions
        return limit if dish.max_portions is None else min(limit, dish.max_portions)

    def _plans(
        self,
        dishes: Sequence[Dish],
        profile: DinerProfile,
        rule: StyleRule,
        assumptions: MealAssumptions,
        scenario: Scenario,
        capacity_g: int,
        required_id: str | None = None,
    ) -> tuple[list[Plan | None], list[bool]]:
        """Best plan at every capacity, and whether the vegetable minimum was given up there."""
        items = []
        for dish in dishes:
            portion = portion_of(dish, scenario, self.policy, precooked=assumptions.precooked)
            if portion is None:
                continue
            preference = (profile.stars_for(dish.id) / DEFAULT_STARS) ** rule.preference_strength
            items.append(
                Item(
                    dish.id,
                    dish.group,
                    portion.value,
                    portion.edible_g,
                    self._limit(dish, assumptions),
                    preference,
                )
            )

        def run(floor: int) -> list[Plan | None]:
            return solve(
                items,
                capacity_g,
                step=self.policy.step_g,
                group_cap=self.policy.group_cap_g,
                decay=rule.decay,
                floor_group=DishGroup.VEGETABLE,
                floor=floor,
                required_id=required_id,
            )

        plans = run(rule.min_vegetable_g)
        if not rule.min_vegetable_g or all(plan is not None for plan in plans):
            return plans, [False] * len(plans)
        relaxed = run(0)
        short = [plan is None for plan in plans]
        return [relaxed[i] if p is None else p for i, p in enumerate(plans)], short

    def _curve(
        self,
        dishes: Sequence[Dish],
        profile: DinerProfile,
        style: EatingStyle,
        assumptions: MealAssumptions,
        capacity_g: int,
    ) -> tuple[ValueCurve, list[Plan], list[bool]]:
        rule = self.policy.styles[style]
        runs = {
            scenario: self._plans(dishes, profile, rule, assumptions, scenario, capacity_g)
            for scenario in Scenario
        }
        base_plans, short = runs[Scenario.BASE]
        low, base, high = (
            [plan.value for plan in runs[s][0]]
            for s in (Scenario.LOW, Scenario.BASE, Scenario.HIGH)
        )
        if not rule.is_plain_value:
            # These styles rank by score, not money, so the cautious menu can come out worth more
            # than the base one. Widen the range so that it always contains the base value.
            low = [min(a, b) for a, b in zip(low, base, strict=True)]
            high = [max(a, b) for a, b in zip(high, base, strict=True)]
        curve = ValueCurve(self.policy.step_g, tuple(low), tuple(base), tuple(high))
        return curve, base_plans, short

    def _items(
        self, dishes: Sequence[Dish], plan: Plan, assumptions: MealAssumptions
    ) -> tuple[MenuItem, ...]:
        by_id = {dish.id: dish for dish in dishes}
        items = []
        for dish_id, count in plan.portions().items():
            dish = by_id[dish_id]
            one = portion_of(dish, Scenario.BASE, self.policy, precooked=assumptions.precooked)
            items.append(MenuItem(dish, count, count * one.edible_g, count * one.value))
        return tuple(sorted(items, key=lambda item: (-item.value, item.dish.id)))

    def _gap_finder(
        self,
        menu: Menu,
        value: ValueRange,
        profile: DinerProfile,
        style: EatingStyle,
        assumptions: MealAssumptions,
    ) -> _GapFinder:
        if not menu.statuses:
            return _GapFinder(value, empty=True)
        usable = menu.dishes(Eligibility.ELIGIBLE)
        unverified = menu.dishes(Eligibility.UNVERIFIED)
        unanswered = menu.dishes(Eligibility.UNANSWERED)

        # Values with some of these dishes added only answer "could the verdict change?". They
        # are never shown.
        def value_with(dishes: Sequence[Dish]) -> ValueRange:
            return self.value_range((*usable, *dishes), profile, style, assumptions)

        def values_with(dishes: Sequence[Dish]) -> list[ValueRange]:
            """All of them, then one at a time. Larger groups are not tried: too many.

            Max Value only grows with more dishes, so adding all of them settles it. In other
            styles one dish alone can matter even when all of them together do not (D-51).
            """
            if not dishes:
                return []
            alone = [] if self.policy.styles[style].is_plain_value else [(d,) for d in dishes]
            return [value_with(group) for group in (dishes, *alone)]

        return _GapFinder(
            value,
            unverified=values_with(unverified),
            unanswered=values_with(unanswered),
            together=value_with((*unverified, *unanswered)) if unverified and unanswered else None,
            thin=self._thin_data(menu, profile, assumptions),
        )

    def _thin_data(
        self, menu: Menu, profile: DinerProfile, assumptions: MealAssumptions
    ) -> DataGap | None:
        """Are there enough valued dishes to judge? A property of the menu, not of the style."""
        missing = len(menu.dishes(Eligibility.MISSING_DATA))
        if not missing:
            return None
        usable = menu.dishes(Eligibility.ELIGIBLE)
        valued = len(usable) + len(menu.dishes(Eligibility.UNVERIFIED))
        if valued < self.policy.min_valued_share * (valued + missing):
            return DataGap.TOO_FEW_VALUED_DISHES
        if self._most_filled(usable, profile, assumptions) < (
            self.policy.min_filled_share * profile.capacity_g
        ):
            return DataGap.CAPACITY_NOT_FILLED
        return None

    def _most_filled(
        self, dishes: Sequence[Dish], profile: DinerProfile, assumptions: MealAssumptions
    ) -> int:
        """Most grams that fit: the same problem, with weight as the value."""
        items = []
        for dish in dishes:
            portion = portion_of(dish, Scenario.BASE, self.policy, precooked=assumptions.precooked)
            if portion is not None:
                grams = portion.edible_g
                items.append(
                    Item(dish.id, dish.group, grams, grams, self._limit(dish, assumptions))
                )
        plans = solve(
            items, profile.capacity_g, step=self.policy.step_g, group_cap=self.policy.group_cap_g
        )
        return plans[-1].weight
