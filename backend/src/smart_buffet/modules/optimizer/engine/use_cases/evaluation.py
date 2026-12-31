"""Is the ticket worth it for this diner, in one eating style (D-46)?"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator, Sequence
from dataclasses import dataclass, field
from enum import StrEnum

from smart_buffet.modules.optimizer.engine.domain.policy import (
    DEFAULT_POLICY,
    EatingStyle,
    EnginePolicy,
    Scenario,
)
from smart_buffet.modules.optimizer.engine.domain.profile import DEFAULT_STARS, DinerProfile
from smart_buffet.modules.optimizer.engine.use_cases.eligibility import Eligibility, Menu
from smart_buffet.modules.optimizer.engine.use_cases.portions import Portion, portion_of
from smart_buffet.modules.optimizer.engine.use_cases.solver import (
    EPSILON,
    Item,
    Knapsack,
    Plan,
    heaviest_fill,
)
from smart_buffet.shared.errors import ValidationError
from smart_buffet.shared.models import MAX_PRICE, Dish, DishGroup, require_int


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

    def __iter__(self) -> Iterator[float]:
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
    """Smallest change of all ingredient prices, in percent, that moves the verdict.

    A verdict without a percentage: a dish with unclear allergens may get in the way sooner than
    the dishes we may count can tell.
    """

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
    thin: tuple[DataGap, ...] = ()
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
        if passed < 3:
            gaps += [gap for gap in self.thin if gap not in gaps]
        return tuple(gaps)

    @property
    def turning_points(self) -> Iterator[float]:
        """Ticket prices at which an uncertain dish may start or stop to matter."""
        together = () if self.together is None else (self.together,)
        for values in (*self.unverified, *self.unanswered, *together):
            yield from values


def _verdict_of(value: ValueRange, price: float, gaps: tuple[DataGap, ...]) -> Verdict:
    return Verdict.INSUFFICIENT_DATA if gaps else VERDICT_BY_PASSED[value.passed(price)]


def sensitivity_of(
    value: ValueRange,
    price: float,
    gaps_at: Callable[[float], tuple[DataGap, ...]] = lambda price: (),
    turning_points: Iterable[float] = (),
) -> Sensitivity:
    """Scaling every ingredient price by f is the same as dividing the ticket price by f, so the
    new verdict, missing data included, is the one at a ticket price on the edge of a scenario.

    An uncertain dish can make the verdict undecidable before that edge. The percentage is then
    left out: it would be a number computed from that dish (D-16)."""
    points = sorted(set(turning_points))
    passed = value.passed(price)
    ordered = sorted(value, reverse=True)
    down = down_to = up = up_to = None

    def verdict_at(new_price: float) -> Verdict:
        return _verdict_of(value, new_price, gaps_at(new_price))

    # Equal scenarios cross the price together, so the verdict may move more than one level.
    if passed > 0:
        edge = ordered[passed - 1]
        down = (price / edge - 1) * 100
        down_to = verdict_at(edge + 10 * EPSILON)
        before = (point + 10 * EPSILON for point in points if price <= point + 10 * EPSILON)
        if any(gaps_at(new_price) for new_price in before if new_price < edge):
            down, down_to = None, Verdict.INSUFFICIENT_DATA
    if passed < 3 and ordered[passed] > 0:
        edge = ordered[passed]
        up = (price / edge - 1) * 100
        up_to = verdict_at(edge)
        if any(gaps_at(point) for point in points if edge + EPSILON < point < price):
            up, up_to = None, Verdict.INSUFFICIENT_DATA
    return Sensitivity(down, down_to, up, up_to)


class MealTables:
    """What is already worked out for one diner, one style and one set of assumptions.

    It lets follow-up questions about the same meal reuse the solver's tables. It holds personal
    data: use it within one call, never store it, and never share it between requests.
    """

    def __init__(
        self,
        policy: EnginePolicy,
        dishes: Sequence[Dish],
        profile: DinerProfile,
        style: EatingStyle,
        assumptions: MealAssumptions,
        reach_g: int,
    ) -> None:
        self.dishes = dishes
        self.capacity_g = profile.capacity_g
        self._policy = policy
        self._profile = profile
        self._rule = policy.styles[style]
        self._assumptions = assumptions
        self._reach_g = reach_g
        self.is_plain_value = self._rule.is_plain_value
        # Vegetable minimums to try in turn: a menu that cannot meet the first goes without.
        floor = self._rule.min_vegetable_g
        self._floors: tuple[int, ...] = (floor, 0) if floor else (0,)
        self._portions: dict[tuple[str, Scenario], Portion | None] = {}
        self._knapsacks: dict[Scenario, Knapsack] = {}
        self._with_one: dict[str, ValueRange] = {}

    def curve(self) -> tuple[ValueCurve, list[Plan], list[bool]]:
        """Values up to the reach, the base plans, and where the vegetable minimum was missed."""
        low_plans, _ = self._plans(Scenario.LOW)
        base_plans, short = self._plans(Scenario.BASE)
        high_plans, _ = self._plans(Scenario.HIGH)
        ranges = [
            self._range(low.value, base.value, high.value)
            for low, base, high in zip(low_plans, base_plans, high_plans, strict=True)
        ]
        curve = ValueCurve(
            self._policy.step_g,
            tuple(r.low for r in ranges),
            tuple(r.base for r in ranges),
            tuple(r.high for r in ranges),
        )
        return curve, base_plans, short

    def portion(self, dish: Dish, scenario: Scenario) -> Portion | None:
        key = (dish.id, scenario)
        if key not in self._portions:
            self._portions[key] = portion_of(
                dish, scenario, self._policy, precooked=self._assumptions.precooked
            )
        return self._portions[key]

    def most_filled_g(self) -> int:
        """Most grams of these dishes that fit, whatever they are worth."""
        return heaviest_fill(
            self._items(self.dishes, Scenario.BASE),
            self.capacity_g,
            step=self._policy.step_g,
            group_cap=self._policy.group_cap_g,
        )

    def value_with_all(self, dishes: Sequence[Dish]) -> ValueRange:
        """Value if all of `dishes` could be eaten too. Never show it if they are unverified."""

        def value(scenario: Scenario) -> float:
            knapsack, items = self._knapsack(scenario), self._items(dishes, scenario)
            for floor in self._floors:
                found = knapsack.value_adding_all(items, floor, self.capacity_g)
                if found is not None:
                    return found
            raise AssertionError("without a minimum, eating nothing is always possible")

        return self._range(value(Scenario.LOW), value(Scenario.BASE), value(Scenario.HIGH))

    def values_with_each(self, dishes: Sequence[Dish]) -> list[ValueRange]:
        """Same as `value_with_all`, for each dish on its own. The dishes must be valued."""
        new = [dish for dish in dishes if dish.id not in self._with_one]
        if new:
            low = self._values_adding_each(new, Scenario.LOW)
            base = self._values_adding_each(new, Scenario.BASE)
            high = self._values_adding_each(new, Scenario.HIGH)
            for dish in new:
                self._with_one[dish.id] = self._range(low[dish.id], base[dish.id], high[dish.id])
        return [self._with_one[dish.id] for dish in dishes]

    def base_values_requiring_each(
        self, dishes: Sequence[Dish], *, may_miss_minimum: bool
    ) -> dict[str, float | None]:
        """Base value when at least one portion of a dish is imposed, for each on its own."""
        found: dict[str, float | None] = {dish.id: None for dish in dishes}
        for floor in self._floors if may_miss_minimum else self._floors[:1]:
            waiting = {dish_id for dish_id, value in found.items() if value is None}
            if waiting:
                knapsack = self._knapsack(Scenario.BASE)
                found |= knapsack.values_requiring_each(waiting, floor, self.capacity_g)
        return found

    # -- internals ---------------------------------------------------------------------------

    def _items(self, dishes: Sequence[Dish], scenario: Scenario) -> list[Item]:
        items = []
        for dish in dishes:
            portion = self.portion(dish, scenario)
            if portion is None:
                continue
            stars = self._profile.stars_for(dish.id)
            items.append(
                Item(
                    dish.id,
                    dish.group,
                    portion.value,
                    portion.edible_g,
                    self._limit(dish),
                    (stars / DEFAULT_STARS) ** self._rule.preference_strength,
                )
            )
        return items

    def _limit(self, dish: Dish) -> int:
        limit = self._assumptions.max_portions or self._policy.default_max_portions
        return limit if dish.max_portions is None else min(limit, dish.max_portions)

    def _range(self, low: float, base: float, high: float) -> ValueRange:
        # The cautious scenario can come out worth more than the base one: its smaller portions may
        # fit where the real one does not, and some styles rank by score, not money. Such luck is
        # no evidence for the ticket, so the range always contains the base value.
        return ValueRange(min(low, base), base, max(high, base))

    def _knapsack(self, scenario: Scenario) -> Knapsack:
        if scenario not in self._knapsacks:
            self._knapsacks[scenario] = Knapsack(
                self._items(self.dishes, scenario),
                self._reach_g,
                step=self._policy.step_g,
                group_cap=self._policy.group_cap_g,
                decay=self._rule.decay,
                floor_group=DishGroup.VEGETABLE,
            )
        return self._knapsacks[scenario]

    def _plans(self, scenario: Scenario) -> tuple[list[Plan], list[bool]]:
        """Best plan at every capacity, and whether the vegetable minimum was given up there."""
        knapsack = self._knapsack(scenario)
        strict = knapsack.plans(self._rule.min_vegetable_g)
        plans = [plan for plan in strict if plan is not None]
        # More room never makes the minimum harder to meet, so only the smallest ones miss it.
        missed = len(strict) - len(plans)
        if missed:
            relaxed = knapsack.plans(capacity=(missed - 1) * self._policy.step_g)
            plans = [plan for plan in relaxed if plan is not None] + plans
        return plans, [index < missed for index in range(len(plans))]

    def _values_adding_each(self, dishes: Sequence[Dish], scenario: Scenario) -> dict[str, float]:
        found: dict[str, float] = {}
        waiting = self._items(dishes, scenario)
        for floor in self._floors:
            if waiting:
                values = self._knapsack(scenario).values_adding_each(
                    waiting, floor, self.capacity_g
                )
                for item, value in zip(waiting, values, strict=True):
                    if value is not None:
                        found[item.id] = value
                waiting = [item for item in waiting if item.id not in found]
        return found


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
        return self.evaluate_with_tables(dishes, price, profile, style, assumptions)[0]

    def evaluate_with_tables(
        self,
        dishes: Sequence[Dish],
        price: int,
        profile: DinerProfile,
        style: EatingStyle | None = None,
        assumptions: MealAssumptions = MealAssumptions(),
    ) -> tuple[Evaluation, MealTables]:
        """Also returns the tables, for a caller with follow-up questions in the same call."""
        # Fees can bring the payable price above the highest list price.
        require_int(price, "price", minimum=1, maximum=10 * MAX_PRICE)
        if len({dish.id for dish in dishes}) != len(dishes):
            raise ValidationError("dishes", "must not repeat an id")
        style = style or self.policy.default_style
        menu = Menu.for_diner(dishes, profile)
        reach = max(self.policy.curve_max_g, profile.capacity_g)
        tables = self._tables(menu, profile, style, assumptions, reach)
        curve, plans, short = tables.curve()

        value = curve.at(profile.capacity_g)
        gaps_at = self._gap_finder(menu, value, tables)
        gaps = gaps_at(price)
        index = profile.capacity_g // self.policy.step_g
        scenarios = (curve.low, curve.base, curve.high)
        evaluation = Evaluation(
            style=style,
            price=price,
            profile=profile,
            assumptions=assumptions,
            menu=menu,
            verdict=_verdict_of(value, price, gaps),
            gaps=gaps,
            near_threshold=not gaps
            and any(abs(v / price - 1) <= self.policy.near_threshold for v in value),
            value=value,
            break_even=BreakEven(*(break_even_of(v, price, curve.step_g) for v in scenarios)),
            first_break_even=BreakEven(
                *(first_break_even_of(v, price, curve.step_g) for v in scenarios)
            ),
            sensitivity=sensitivity_of(value, price, gaps_at, gaps_at.turning_points),
            curve=curve,
            items=self._items(tables, plans[index]),
            vegetable_floor_missed=short[index] and plans[index].weight > 0,
        )
        return evaluation, tables

    def tables_for(self, evaluation: Evaluation) -> MealTables:
        """Tables for follow-up questions, when those of the evaluation were not kept."""
        return self._tables(
            evaluation.menu,
            evaluation.profile,
            evaluation.style,
            evaluation.assumptions,
            evaluation.profile.capacity_g,
        )

    def outcome_if(
        self, evaluation: Evaluation, assumptions: MealAssumptions
    ) -> tuple[Verdict, float]:
        """Verdict and base value under other assumptions, without the rest of an evaluation."""
        menu, profile = evaluation.menu, evaluation.profile
        tables = self._tables(menu, profile, evaluation.style, assumptions, profile.capacity_g)
        value = tables.curve()[0].at(profile.capacity_g)
        gaps = self._gap_finder(menu, value, tables)(evaluation.price)
        return _verdict_of(value, evaluation.price, gaps), value.base

    def value_range(
        self,
        dishes: Sequence[Dish],
        profile: DinerProfile,
        style: EatingStyle,
        assumptions: MealAssumptions,
    ) -> ValueRange:
        """Value of a hypothetical menu. Callers must never show it if it uses unverified dishes."""
        tables = MealTables(self.policy, dishes, profile, style, assumptions, profile.capacity_g)
        return tables.curve()[0].at(profile.capacity_g)

    def value_change_if_included(self, evaluation: Evaluation, dish: Dish) -> float | None:
        """`value_changes_if_included` for a single dish."""
        return self.value_changes_if_included(evaluation, (dish,))[0]

    def value_changes_if_included(
        self, evaluation: Evaluation, dishes: Sequence[Dish], tables: MealTables | None = None
    ) -> list[float | None]:
        """Change of the menu's base value when at least one portion of a dish is imposed, for
        each dish on its own.

        None when it does not fit together with the style's own rules. It can be positive outside
        Max Value, where the style may skip a dish that is worth more money.
        """
        usable = {dish.id: dish for dish in evaluation.menu.dishes(Eligibility.ELIGIBLE)}
        if any(usable.get(dish.id) != dish for dish in dishes):
            raise ValueError("the dish must be eligible for this diner")
        tables = tables or self.tables_for(evaluation)
        required = tables.base_values_requiring_each(
            dishes, may_miss_minimum=evaluation.vegetable_floor_missed
        )
        current = sum(item.value for item in evaluation.items)
        values = [required[dish.id] for dish in dishes]
        return [None if value is None else value - current for value in values]

    # -- internals ---------------------------------------------------------------------------

    def _tables(
        self,
        menu: Menu,
        profile: DinerProfile,
        style: EatingStyle,
        assumptions: MealAssumptions,
        reach_g: int,
    ) -> MealTables:
        """Built from eligible dishes only: nothing else may reach a shown number (D-16)."""
        usable = menu.dishes(Eligibility.ELIGIBLE)
        return MealTables(self.policy, usable, profile, style, assumptions, reach_g)

    def _items(self, tables: MealTables, plan: Plan) -> tuple[MenuItem, ...]:
        by_id = {dish.id: dish for dish in tables.dishes}
        items = []
        for dish_id, count in plan.portions().items():
            dish = by_id[dish_id]
            one = tables.portion(dish, Scenario.BASE)
            assert one is not None, "a plan only holds dishes with a known portion"
            items.append(MenuItem(dish, count, count * one.edible_g, count * one.value))
        return tuple(sorted(items, key=lambda item: (-item.value, item.dish.id)))

    def _gap_finder(self, menu: Menu, value: ValueRange, tables: MealTables) -> _GapFinder:
        if not menu.statuses:
            return _GapFinder(value, empty=True)
        unverified = menu.dishes(Eligibility.UNVERIFIED)
        unanswered = menu.dishes(Eligibility.UNANSWERED)
        both = (*unverified, *unanswered) if unverified and unanswered else ()

        # Values with some of these dishes added only answer "could the verdict change?". They
        # are never shown.
        def values_with(dishes: Sequence[Dish]) -> list[ValueRange]:
            """All of them, then one at a time. Larger groups are not tried: too many.

            Max Value only grows with more dishes, so adding all of them settles it. In other
            styles one dish alone can matter even when all of them together do not (D-51).
            """
            if not dishes:
                return []
            alone = [] if tables.is_plain_value else tables.values_with_each(dishes)
            return [tables.value_with_all(dishes), *alone]

        return _GapFinder(
            value,
            unverified=values_with(unverified),
            unanswered=values_with(unanswered),
            together=tables.value_with_all(both) if both else None,
            thin=self._thin_data(menu, tables),
        )

    def _thin_data(self, menu: Menu, tables: MealTables) -> tuple[DataGap, ...]:
        """Are there enough valued dishes to judge? A property of the menu, not of the style."""
        missing = len(menu.dishes(Eligibility.MISSING_DATA))
        if not missing:
            return ()
        unverified = len(menu.dishes(Eligibility.UNVERIFIED))
        unanswered = len(menu.dishes(Eligibility.UNANSWERED))

        def too_few(valued: int) -> bool:
            return valued < self.policy.min_valued_share * (valued + missing)

        usable = len(tables.dishes)
        if too_few(usable + unanswered + unverified):
            return (DataGap.TOO_FEW_VALUED_DISHES,)
        # "It does contain that" takes a dish off this diner's menu. If such answers could leave
        # too few valued dishes, the verdict already depends on them (D-59).
        if too_few(usable):
            asked = (DataGap.ALLERGENS_UNVERIFIED,) if unverified else ()
            # Good answers about the unverified dishes may be enough on their own.
            unclear = (DataGap.ALLERGENS_UNANSWERED,) if too_few(usable + unverified) else ()
            return (*asked, *unclear)
        if tables.most_filled_g() < self.policy.min_filled_share * tables.capacity_g:
            return (DataGap.CAPACITY_NOT_FILLED,)
        return ()
