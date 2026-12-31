"""Decides which dishes may be used for one diner. This is the allergy gate (D-16)."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field
from enum import StrEnum

from smart_buffet.modules.optimizer.engine.domain.profile import DinerProfile
from smart_buffet.shared.models import AllergenGroup, AllergenStatus, Dish


class Eligibility(StrEnum):
    ELIGIBLE = "eligible"
    UNVERIFIED = "unverified"  # valued, but a declared allergen was never asked about
    UNANSWERED = "unanswered"  # valued, asked, and the restaurant could not tell
    MISSING_DATA = "missing_data"
    EXCLUDED = "excluded"


class ExclusionReason(StrEnum):
    AVOIDED = "avoided"
    CONTAINS_ALLERGEN = "contains_allergen"
    CLASSIFICATION_UNCONFIRMED = "classification_unconfirmed"
    MISSING_VALUE = "missing_value"
    ALLERGEN_UNVERIFIED = "allergen_unverified"
    ALLERGEN_UNANSWERED = "allergen_unanswered"


@dataclass(frozen=True, slots=True)
class DishStatus:
    """Only the dish shows in `repr`: the rest would tell what the diner is allergic to."""

    dish: Dish
    eligibility: Eligibility = field(repr=False)
    reason: ExclusionReason | None = field(default=None, repr=False)
    allergens: tuple[AllergenGroup, ...] = field(default=(), repr=False)


def classify(dish: Dish, profile: DinerProfile) -> DishStatus:
    """Exactly one status per dish. A dish is eligible only if every declared allergen was
    answered with "not used"; anything else, including silence, keeps it out."""
    if dish.id in profile.avoided_dish_ids:
        return DishStatus(dish, Eligibility.EXCLUDED, ExclusionReason.AVOIDED)

    declared = {group: dish.allergen_status(group) for group in sorted(profile.allergens)}
    contained = tuple(g for g, status in declared.items() if status is AllergenStatus.CONTAINS)
    if contained:
        return DishStatus(dish, Eligibility.EXCLUDED, ExclusionReason.CONTAINS_ALLERGEN, contained)
    if not dish.classification_confirmed:
        return DishStatus(
            dish, Eligibility.MISSING_DATA, ExclusionReason.CLASSIFICATION_UNCONFIRMED
        )
    if not dish.is_valued:
        return DishStatus(dish, Eligibility.MISSING_DATA, ExclusionReason.MISSING_VALUE)

    unanswered = tuple(g for g, s in declared.items() if s is AllergenStatus.UNANSWERED)
    if unanswered:
        # One question without an answer keeps the dish out, so asking about the rest is no use.
        return DishStatus(
            dish, Eligibility.UNANSWERED, ExclusionReason.ALLERGEN_UNANSWERED, unanswered
        )
    pending = tuple(g for g, s in declared.items() if s is not AllergenStatus.NOT_REPORTED)
    if pending:
        return DishStatus(
            dish, Eligibility.UNVERIFIED, ExclusionReason.ALLERGEN_UNVERIFIED, pending
        )
    return DishStatus(dish, Eligibility.ELIGIBLE)


@dataclass(frozen=True, slots=True)
class Menu:
    """A ticket's dishes sorted for one diner."""

    statuses: tuple[DishStatus, ...]

    @classmethod
    def for_diner(cls, dishes: Iterable[Dish], profile: DinerProfile) -> Menu:
        return cls(tuple(classify(dish, profile) for dish in dishes))

    def dishes(self, *wanted: Eligibility) -> tuple[Dish, ...]:
        """Dishes with one of the wanted statuses, in menu order."""
        return tuple(s.dish for s in self.statuses if s.eligibility in wanted)

    @property
    def not_usable(self) -> tuple[DishStatus, ...]:
        return tuple(s for s in self.statuses if s.eligibility is not Eligibility.ELIGIBLE)
