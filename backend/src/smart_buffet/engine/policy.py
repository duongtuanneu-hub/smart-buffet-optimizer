"""Every tunable number of the engine, in one place.

Unless a line cites a decision (D-xx), its value is PROVISIONAL and repeats what the frozen
prototype used. The Product Owner has not settled P-10, P-17, P-27 or P-31 (DECISIONS.md).
Settling one means changing a value here, not the algorithm.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from fractions import Fraction
from types import MappingProxyType


class EatingStyle(StrEnum):
    MAX_VALUE = "max_value"
    BALANCED = "balanced"
    PERSONALIZED = "personalized"


class Scenario(StrEnum):
    LOW = "low"
    BASE = "base"
    HIGH = "high"


@dataclass(frozen=True, slots=True)
class ScenarioFactors:
    """Multipliers applied together to price, bought weight and edible ratio."""

    price: Fraction
    portion: Fraction
    edible_ratio: Fraction


@dataclass(frozen=True, slots=True)
class StyleRule:
    """How a style ranks portions. The defaults rank by plain value, which is Max Value."""

    decay: float = 1.0  # the k-th portion of a dish scores decay ** (k - 1)
    min_vegetable_g: int = 0
    preference_strength: float = 0.0  # score is multiplied by (stars / 3) ** strength

    @property
    def is_plain_value(self) -> bool:
        return self == StyleRule()


def _factors(price: str, portion: str, edible_ratio: str) -> ScenarioFactors:
    return ScenarioFactors(Fraction(price), Fraction(portion), Fraction(edible_ratio))


@dataclass(frozen=True, slots=True)
class EnginePolicy:
    # P-10: algorithm
    step_g: int = 5
    group_cap_g: int = 250
    default_max_portions: int = 3
    styles: Mapping[EatingStyle, StyleRule] = field(
        default_factory=lambda: MappingProxyType(
            {
                EatingStyle.MAX_VALUE: StyleRule(),
                EatingStyle.BALANCED: StyleRule(decay=0.6, min_vegetable_g=80),
                # P-31: whether the diner can change the strength
                EatingStyle.PERSONALIZED: StyleRule(decay=0.8, preference_strength=1.0),
            }
        )
    )
    # P-17: verdict
    scenarios: Mapping[Scenario, ScenarioFactors] = field(
        default_factory=lambda: MappingProxyType(
            {
                Scenario.LOW: _factors("0.65", "0.75", "1.25"),
                Scenario.BASE: _factors("1", "1", "1"),
                Scenario.HIGH: _factors("1.5", "1.25", "0.8"),
            }
        )
    )
    min_valued_share: Fraction = Fraction(7, 10)
    min_filled_share: Fraction = Fraction(8, 10)
    near_threshold: float = 0.05
    # Settled by D-49: style used when the diner has not chosen one
    default_style: EatingStyle = EatingStyle.BALANCED
    # Accepted capacity, and how far the value curve looks for a break-even point
    min_capacity_g: int = 150
    max_capacity_g: int = 800
    curve_max_g: int = 900


DEFAULT_POLICY = EnginePolicy()
