"""What to ask the restaurant before buying, most decisive first (D-35, D-51).

Which kinds of question belong here is still open (P-33). No number computed from an unverified
dish leaves this module: only the order, a priority, and whether the verdict could change.
"""

from __future__ import annotations

from collections.abc import Collection
from dataclasses import dataclass, replace
from enum import StrEnum

from smart_buffet.domain.models import Dish
from smart_buffet.engine.eligibility import Eligibility
from smart_buffet.engine.evaluation import (
    VERDICT_BY_PASSED,
    DataGap,
    Evaluation,
    Evaluator,
    Verdict,
)

MAX_DISHES_ASKED_ONE_BY_ONE = 3


class QuestionTopic(StrEnum):
    ALLERGENS = "allergens"
    REMAINING_ALLERGENS = "remaining_allergens"
    PRECOOKED = "precooked"
    PORTION_LIMIT = "portion_limit"
    PORTION_WEIGHT = "portion_weight"
    PRICE_INCLUDES = "price_includes"


# Asked once per restaurant. The answers to the other topics are recorded on the dishes.
GENERAL_TOPICS = (
    QuestionTopic.PRECOOKED,
    QuestionTopic.PORTION_LIMIT,
    QuestionTopic.PRICE_INCLUDES,
)


class Priority(StrEnum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


@dataclass(frozen=True, slots=True)
class Question:
    topic: QuestionTopic
    priority: Priority
    dishes: tuple[Dish, ...] = ()
    verdict_if_so: Verdict | None = None  # set only when the answer would change the verdict


@dataclass(frozen=True, slots=True)
class _Impact:
    """What confirming one unverified dish would do. Used for ranking, never shown (D-16)."""

    dish: Dish
    levels: int  # how far the verdict would move
    value: float  # how much the base value would move


def _impact(evaluation: Evaluation, evaluator: Evaluator, dish: Dish) -> _Impact:
    usable = evaluation.menu.dishes(Eligibility.ELIGIBLE)
    value = evaluator.value_range(
        (*usable, dish), evaluation.profile, evaluation.style, evaluation.assumptions
    )
    return _Impact(
        dish,
        abs(value.passed(evaluation.price) - evaluation.passed),
        abs(value.base - evaluation.value.base),
    )


def _levels_between(one: Verdict, other: Verdict) -> int:
    if Verdict.INSUFFICIENT_DATA in (one, other):
        return int(one is not other)
    return abs(VERDICT_BY_PASSED.index(one) - VERDICT_BY_PASSED.index(other))


def questions_for(
    evaluation: Evaluation, evaluator: Evaluator, answered: Collection[QuestionTopic] = ()
) -> tuple[Question, ...]:
    """The first question is the one worth asking first. Call again after every answer."""
    menu = evaluation.menu
    usable = menu.dishes(Eligibility.ELIGIBLE)
    order = list(Priority)
    ranked: list[tuple[tuple, Question]] = []

    def add(question: Question, levels: int = 0, value: float = 0) -> None:
        ranked.append(((order.index(question.priority), -levels, -value), question))

    # While unverified dishes block the verdict, nothing is more useful to ask.
    blocked = DataGap.ALLERGENS_UNVERIFIED in evaluation.gaps
    impacts = sorted(
        (_impact(evaluation, evaluator, dish) for dish in menu.dishes(Eligibility.UNVERIFIED)),
        key=lambda i: (-i.levels, -i.value),
    )
    for impact in impacts[:MAX_DISHES_ASKED_ONE_BY_ONE]:
        moves_value = Priority.MEDIUM if impact.value > 1 else Priority.LOW
        priority = Priority.HIGH if blocked else moves_value
        question = Question(QuestionTopic.ALLERGENS, priority, (impact.dish,))
        add(question, impact.levels, impact.value)
    if rest := impacts[MAX_DISHES_ASKED_ONE_BY_ONE:]:
        priority = Priority.HIGH if any(i.levels for i in rest) else Priority.LOW
        dishes = tuple(impact.dish for impact in rest)
        add(Question(QuestionTopic.REMAINING_ALLERGENS, priority, dishes))

    def suppose(topic: QuestionTopic, dishes: tuple[Dish, ...], **change) -> None:
        if topic in answered:
            return
        after = evaluator.evaluate(
            [status.dish for status in menu.statuses],
            evaluation.price,
            evaluation.profile,
            evaluation.style,
            replace(evaluation.assumptions, **change),
        )
        if evaluation.is_conclusive and after.verdict is not evaluation.verdict:
            levels = _levels_between(evaluation.verdict, after.verdict)
            value = abs(after.value.base - evaluation.value.base)
            add(Question(topic, Priority.HIGH, dishes, after.verdict), levels, value)
        else:
            add(Question(topic, Priority.MEDIUM, dishes))

    precookable = tuple(dish for dish in usable if dish.precooked_price)
    if precookable and not evaluation.assumptions.precooked:
        suppose(QuestionTopic.PRECOOKED, precookable, precooked=True)
    if usable and evaluation.assumptions.max_portions != 1:
        suppose(QuestionTopic.PORTION_LIMIT, (), max_portions=1)

    weightless = tuple(
        dish for dish in menu.dishes(Eligibility.MISSING_DATA) if dish.portion_g is None
    )
    if weightless:
        missing = {DataGap.TOO_FEW_VALUED_DISHES, DataGap.CAPACITY_NOT_FILLED}
        priority = Priority.HIGH if missing & set(evaluation.gaps) else Priority.MEDIUM
        add(Question(QuestionTopic.PORTION_WEIGHT, priority, weightless))
    if QuestionTopic.PRICE_INCLUDES not in answered:
        add(Question(QuestionTopic.PRICE_INCLUDES, Priority.LOW))

    return tuple(question for _, question in sorted(ranked, key=lambda pair: pair[0]))
