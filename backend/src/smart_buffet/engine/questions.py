"""What to ask the restaurant before buying, most decisive first (D-35).

Which kinds of question belong here is still open (P-33). No number computed from an unverified
dish leaves this module: only the order and a priority.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from enum import StrEnum

from smart_buffet.domain.models import Dish
from smart_buffet.engine.eligibility import Eligibility
from smart_buffet.engine.evaluation import VERDICT_BY_PASSED, Evaluation, Evaluator, Verdict

MAX_DISHES_ASKED_ONE_BY_ONE = 3


class QuestionTopic(StrEnum):
    ALLERGENS = "allergens"
    REMAINING_ALLERGENS = "remaining_allergens"
    PRECOOKED = "precooked"
    PORTION_LIMIT = "portion_limit"
    PORTION_WEIGHT = "portion_weight"
    PRICE_INCLUDES = "price_includes"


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


def questions_for(evaluation: Evaluation, evaluator: Evaluator) -> tuple[Question, ...]:
    menu, profile, style = evaluation.menu, evaluation.profile, evaluation.style
    usable = menu.dishes(Eligibility.ELIGIBLE)
    questions: list[Question] = []

    impact = {
        dish.id: abs(
            evaluator.value_range((*usable, dish), profile, style, evaluation.assumptions).base
            - evaluation.value.base
        )
        for dish in menu.dishes(Eligibility.UNVERIFIED)
    }
    waiting = sorted(menu.dishes(Eligibility.UNVERIFIED), key=lambda d: -impact[d.id])
    for dish in waiting[:MAX_DISHES_ASKED_ONE_BY_ONE]:
        priority = Priority.HIGH if impact[dish.id] > 1 else Priority.LOW
        questions.append(Question(QuestionTopic.ALLERGENS, priority, (dish,)))
    if rest := tuple(waiting[MAX_DISHES_ASKED_ONE_BY_ONE:]):
        questions.append(Question(QuestionTopic.REMAINING_ALLERGENS, Priority.LOW, rest))

    def supposing(topic: QuestionTopic, dishes: tuple[Dish, ...], **change) -> Question:
        assumptions = replace(evaluation.assumptions, **change)
        value = evaluator.value_range(usable, profile, style, assumptions)
        verdict = VERDICT_BY_PASSED[value.passed(evaluation.price)]
        if evaluation.is_conclusive and verdict is not evaluation.verdict:
            return Question(topic, Priority.HIGH, dishes, verdict)
        return Question(topic, Priority.MEDIUM, dishes)

    precookable = tuple(dish for dish in usable if dish.precooked_price)
    if precookable and not evaluation.assumptions.precooked:
        questions.append(supposing(QuestionTopic.PRECOOKED, precookable, precooked=True))
    if usable and evaluation.assumptions.max_portions != 1:
        questions.append(supposing(QuestionTopic.PORTION_LIMIT, (), max_portions=1))

    weightless = tuple(
        dish for dish in menu.dishes(Eligibility.MISSING_DATA) if dish.portion_g is None
    )
    if weightless:
        questions.append(Question(QuestionTopic.PORTION_WEIGHT, Priority.MEDIUM, weightless))
    questions.append(Question(QuestionTopic.PRICE_INCLUDES, Priority.LOW))

    order = list(Priority)
    return tuple(sorted(questions, key=lambda q: order.index(q.priority)))
