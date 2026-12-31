"""Which of two tickets suits the same diner better (D-34)?"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from smart_buffet.modules.optimizer.engine.use_cases.evaluation import Evaluation


class ComparisonOutcome(StrEnum):
    FIRST = "first"
    SECOND = "second"
    NEITHER = "neither"  # both comparable, none is favourable
    INSUFFICIENT_DATA = "insufficient_data"


@dataclass(frozen=True, slots=True)
class Comparison:
    outcome: ComparisonOutcome
    first: Evaluation
    second: Evaluation


def _comparable(evaluation: Evaluation) -> bool:
    """A ticket whose every dish still waits for an answer has a verdict on its price at most."""
    return evaluation.is_conclusive and (evaluation.has_usable_dishes or not evaluation.uncounted)


def larger_margin(first: float, second: float) -> ComparisonOutcome:
    return ComparisonOutcome.SECOND if second >= first else ComparisonOutcome.FIRST


def compare(first: Evaluation, second: Evaluation) -> Comparison:
    if (first.style, first.profile, first.assumptions) != (
        second.style,
        second.profile,
        second.assumptions,
    ):
        raise ValueError("both evaluations must use the same diner, style and assumptions")
    if not _comparable(first) or not _comparable(second):
        outcome = ComparisonOutcome.INSUFFICIENT_DATA
    elif not first.verdict.is_favourable and not second.verdict.is_favourable:
        outcome = ComparisonOutcome.NEITHER
    else:
        outcome = larger_margin(first.margin, second.margin)
    return Comparison(outcome, first, second)
