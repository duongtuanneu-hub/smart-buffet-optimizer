"""Answers the diner's questions about tickets."""

from __future__ import annotations

import logging
import time
from collections.abc import Mapping
from dataclasses import dataclass, field, replace

from smart_buffet.modules.menu.models import Restaurant
from smart_buffet.modules.menu.ports import RestaurantReader, menu_access
from smart_buffet.modules.optimizer.engine.domain.policy import EatingStyle
from smart_buffet.modules.optimizer.engine.domain.profile import DinerProfile
from smart_buffet.modules.optimizer.engine.use_cases.comparison import Comparison, compare
from smart_buffet.modules.optimizer.engine.use_cases.eligibility import Eligibility
from smart_buffet.modules.optimizer.engine.use_cases.evaluation import (
    Evaluation,
    Evaluator,
    MealAssumptions,
    MealTables,
)
from smart_buffet.modules.optimizer.engine.use_cases.questions import (
    Question,
    QuestionTopic,
    questions_for,
)
from smart_buffet.shared.errors import ValidationError
from smart_buffet.shared.models import Dish, TicketTier

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class TicketRequest:
    restaurant_id: str
    tier_id: str
    profile: DinerProfile
    style: EatingStyle | None = None
    assumptions: MealAssumptions = field(default_factory=MealAssumptions)
    answered: frozenset[QuestionTopic] = frozenset()  # general questions not to ask again


@dataclass(frozen=True, slots=True)
class Changes:
    """A what-if. None keeps the current value; `stars` only changes the dishes it names."""

    capacity_g: int | None = None
    payable_price: int | None = None
    style: EatingStyle | None = None
    max_portions: int | None = None
    precooked: bool | None = None
    stars: Mapping[str, int] = field(default_factory=dict, repr=False)


@dataclass(frozen=True, slots=True)
class NotChosen:
    dish: Dish
    value_change: float | None  # None: one portion does not fit


@dataclass(frozen=True, slots=True)
class Advice:
    restaurant: Restaurant
    tier: TicketTier
    evaluation: Evaluation
    other_styles: tuple[Evaluation, ...] = ()
    questions: tuple[Question, ...] = ()
    not_chosen: tuple[NotChosen, ...] = field(default=(), repr=False)


@dataclass(frozen=True, slots=True)
class WhatIf:
    before: Evaluation
    after: Evaluation


class TicketAdvisor:
    def __init__(self, restaurants: RestaurantReader, evaluator: Evaluator | None = None):
        self._restaurants = restaurants
        self._evaluator = evaluator or Evaluator()

    def for_ticket(self, request: TicketRequest) -> TicketAnalysis:
        """One read per request. All styles, comparisons and references share this menu."""
        with menu_access():
            restaurant = self._restaurants.get(request.restaurant_id)
        return TicketAnalysis(restaurant, request, self._evaluator)

    def advise(self, request: TicketRequest) -> Advice:
        return self.for_ticket(request).advise()

    def evaluate_styles(self, request: TicketRequest) -> tuple[Evaluation, ...]:
        return self.for_ticket(request).evaluate_styles()

    def evaluate(self, request: TicketRequest) -> Evaluation:
        return self.for_ticket(request).evaluate()

    def compare(self, request: TicketRequest, other_tier_id: str) -> Comparison:
        return self.for_ticket(request).compare(other_tier_id)

    def compare_with_reference(
        self, request: TicketRequest, other_tier_id: str
    ) -> tuple[Comparison, Comparison | None]:
        return self.for_ticket(request).compare_with_reference(other_tier_id)

    def what_if(self, request: TicketRequest, changes: Changes) -> WhatIf:
        return self.for_ticket(request).what_if(changes)

    def what_if_with_reference(
        self, request: TicketRequest, changes: Changes
    ) -> tuple[WhatIf, WhatIf | None]:
        return self.for_ticket(request).what_if_with_reference(changes)


@dataclass(frozen=True, slots=True)
class TicketAnalysis:
    """Request-scoped calculations on a single immutable restaurant snapshot."""

    restaurant: Restaurant
    _request: TicketRequest = field(repr=False)
    _evaluator: Evaluator = field(repr=False)

    @property
    def tier(self) -> TicketTier:
        self._check_profile(self.restaurant, self._request.profile)
        return self.restaurant.tier(self._request.tier_id)

    def advise(self) -> Advice:
        """The full answer: verdict, other styles, questions, and why dishes were left out."""
        request = self._request
        restaurant, tier = self.restaurant, self.tier
        style, *other_styles = self._styles(request)
        # The tables stay inside this call: they hold the diner's profile.
        evaluation, tables = self._evaluate_with_tables(
            restaurant, tier, replace(request, style=style)
        )
        others = tuple(
            self._evaluate(restaurant, tier, replace(request, style=style))
            for style in other_styles
        )
        chosen = {item.dish.id for item in evaluation.items}
        left_out = [
            dish for dish in evaluation.menu.dishes(Eligibility.ELIGIBLE) if dish.id not in chosen
        ]
        changes = self._evaluator.value_changes_if_included(evaluation, left_out, tables)
        not_chosen = tuple(
            NotChosen(dish, change) for dish, change in zip(left_out, changes, strict=True)
        )
        questions = questions_for(evaluation, self._evaluator, request.answered, tables)
        return Advice(restaurant, tier, evaluation, others, questions, not_chosen)

    def evaluate_styles(self) -> tuple[Evaluation, ...]:
        """Every style, the chosen one first (D-49)."""
        tier = self.tier
        return tuple(
            self._evaluate(self.restaurant, tier, replace(self._request, style=style))
            for style in self._styles(self._request)
        )

    def evaluate(self) -> Evaluation:
        return self._evaluate(self.restaurant, self.tier, self._request)

    def compare(self, other_tier_id: str) -> Comparison:
        """Dishes the diner mentioned may exist in only one of the two tiers (P-35)."""
        if other_tier_id == self._request.tier_id:
            raise ValidationError("other_tier_id", "must be a different ticket tier")
        first = self.evaluate()
        other = self.restaurant.tier(other_tier_id)
        return compare(first, self._evaluate(self.restaurant, other, self._request))

    def compare_with_reference(self, other_tier_id: str) -> tuple[Comparison, Comparison | None]:
        """Also compare in Max Value unless that is the chosen style (D-49)."""
        result = self.compare(other_tier_id)
        if result.first.style is EatingStyle.MAX_VALUE:
            return result, None
        return result, self._max_value().compare(other_tier_id)

    def _max_value(self) -> TicketAnalysis:
        return replace(self, _request=replace(self._request, style=EatingStyle.MAX_VALUE))

    def what_if_with_reference(self, changes: Changes) -> tuple[WhatIf, WhatIf | None]:
        """Also try Max Value unless the change leads there anyway (D-49)."""
        result = self.what_if(changes)
        if result.after.style is EatingStyle.MAX_VALUE:
            return result, None
        return result, self._max_value().what_if(replace(changes, style=None))

    def what_if(self, changes: Changes) -> WhatIf:
        """Try other conditions without modifying the request or the menu."""
        restaurant, tier, request = self.restaurant, self.tier, self._request
        profile, assumptions = request.profile, request.assumptions
        if changes.capacity_g is not None:
            profile = replace(profile, capacity_g=changes.capacity_g)
        if changes.stars:
            profile = replace(profile, stars={**profile.stars, **changes.stars})
        if changes.max_portions is not None:
            assumptions = replace(assumptions, max_portions=changes.max_portions)
        if changes.precooked is not None:
            assumptions = replace(assumptions, precooked=changes.precooked)
        changed = replace(
            request,
            profile=profile,
            assumptions=assumptions,
            style=changes.style or request.style,
        )
        self._check_profile(restaurant, profile)
        return WhatIf(
            before=self._evaluate(restaurant, tier, request),
            after=self._evaluate(restaurant, tier, changed, price=changes.payable_price),
        )

    def _styles(self, request: TicketRequest) -> list[EatingStyle]:
        chosen = request.style or self._evaluator.policy.default_style
        return [chosen, *(style for style in EatingStyle if style is not chosen)]

    def _check_profile(self, restaurant: Restaurant, profile: DinerProfile) -> None:
        policy = self._evaluator.policy
        if not policy.min_capacity_g <= profile.capacity_g <= policy.max_capacity_g:
            raise ValidationError(
                "profile.capacity_g",
                f"must be from {policy.min_capacity_g} to {policy.max_capacity_g}",
            )
        if not profile.mentioned_dish_ids <= {dish.id for dish in restaurant.dishes}:
            raise ValidationError("profile", "mentions a dish this restaurant does not have")

    def _evaluate(
        self,
        restaurant: Restaurant,
        tier: TicketTier,
        request: TicketRequest,
        price: int | None = None,
    ) -> Evaluation:
        return self._evaluate_with_tables(restaurant, tier, request, price)[0]

    def _evaluate_with_tables(
        self,
        restaurant: Restaurant,
        tier: TicketTier,
        request: TicketRequest,
        price: int | None = None,
    ) -> tuple[Evaluation, MealTables]:
        started = time.perf_counter()
        evaluation, tables = self._evaluator.evaluate_with_tables(
            restaurant.menu(tier),
            tier.payable_price if price is None else price,
            request.profile,
            request.style,
            request.assumptions,
        )
        # Only catalogue ids and timing. A verdict next to a profile is personal.
        logger.info(
            "evaluated restaurant=%s tier=%s in %.0f ms",
            restaurant.id,
            tier.id,
            (time.perf_counter() - started) * 1000,
        )
        return evaluation, tables
