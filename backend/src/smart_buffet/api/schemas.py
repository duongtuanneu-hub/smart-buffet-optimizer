"""Requests for ticket calculations."""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import Field

from smart_buffet.application.advisor import Changes, TicketRequest
from smart_buffet.engine.evaluation import MealAssumptions
from smart_buffet.engine.policy import DEFAULT_POLICY, EatingStyle
from smart_buffet.engine.questions import QuestionTopic
from smart_buffet.modules.menu.service import (
    MAX_DISHES,
)
from smart_buffet.shared.models import (
    MAX_PRICE,
    AllergenGroup,
    DinerProfile,
)
from smart_buffet.shared.schema import (
    ApiModel,
    Id,
    example,
)

Capacity = Annotated[
    int,
    Field(
        strict=True,
        ge=DEFAULT_POLICY.min_capacity_g,
        le=DEFAULT_POLICY.max_capacity_g,
        description="Sức ăn, gram ăn được",
    ),
]
Stars = Annotated[
    dict[Id, Annotated[int, Field(strict=True, ge=1, le=5)]],
    Field(max_length=MAX_DISHES, description="Mã món và số sao; món không nhắc tới là 3 sao"),
]
MaxPortions = Annotated[int, Field(strict=True, ge=1, le=20)]


# -- Calculations: requests --------------------------------------------------------------------


class ProfileIn(ApiModel):
    """Người ăn. Chỉ dùng cho một request, không lưu và không ghi log."""

    capacity_g: Capacity
    allergens: list[AllergenGroup] = Field(default=[], max_length=len(AllergenGroup))
    avoided_dish_ids: list[Id] = Field(default=[], max_length=MAX_DISHES)
    stars: Stars = Field(default={})

    def profile(self) -> DinerProfile:
        return DinerProfile(
            capacity_g=self.capacity_g,
            allergens=frozenset(self.allergens),
            avoided_dish_ids=frozenset(self.avoided_dish_ids),
            stars=self.stars,
        )


class AssumptionsIn(ApiModel):
    precooked: Annotated[bool, Field(strict=True)] = False
    max_portions: MaxPortions | None = None


_TICKET = {
    "restaurant_id": "mau",
    "tier_id": "premium",
    "profile": {"capacity_g": 450, "allergens": ["crustaceans"], "stars": {"muc": 5}},
}


class EvaluationsIn(ApiModel):
    model_config = example(_TICKET)
    restaurant_id: Id
    tier_id: Id
    profile: ProfileIn
    style: EatingStyle | None = Field(
        default=None, description=f"Bỏ trống thì dùng `{DEFAULT_POLICY.default_style.value}`"
    )
    assumptions: AssumptionsIn = AssumptionsIn()

    def ticket(self) -> TicketRequest:
        return TicketRequest(
            restaurant_id=self.restaurant_id,
            tier_id=self.tier_id,
            profile=self.profile.profile(),
            style=self.style,
            assumptions=MealAssumptions(self.assumptions.precooked, self.assumptions.max_portions),
        )


class AdviceIn(EvaluationsIn):
    answered: list[
        Literal[QuestionTopic.PRECOOKED, QuestionTopic.PORTION_LIMIT, QuestionTopic.PRICE_INCLUDES]
    ] = Field(default=[], max_length=3, description="Câu hỏi chung đã hỏi rồi")


class ComparisonIn(EvaluationsIn):
    model_config = example({**_TICKET, "other_tier_id": "standard"})
    other_tier_id: Id


class ChangesIn(ApiModel):
    """Trường bỏ trống giữ nguyên."""

    capacity_g: Capacity | None = None
    payable_price: Annotated[int, Field(strict=True, ge=1, le=10 * MAX_PRICE)] | None = None
    style: EatingStyle | None = None
    max_portions: MaxPortions | None = None
    precooked: Annotated[bool, Field(strict=True)] | None = None
    stars: Stars = Field(default={})

    def changes(self) -> Changes:
        return Changes(**self.model_dump())


class WhatIfIn(EvaluationsIn):
    model_config = example({**_TICKET, "changes": {"capacity_g": 300, "payable_price": 500000}})
    changes: ChangesIn
