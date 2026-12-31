"""HTTP requests and responses for ticket calculations."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from typing import Annotated, Literal

from pydantic import Field

from smart_buffet.modules.menu.service import MAX_DISHES
from smart_buffet.modules.optimizer.engine.domain.policy import DEFAULT_POLICY, EatingStyle
from smart_buffet.modules.optimizer.engine.domain.profile import DinerProfile
from smart_buffet.modules.optimizer.engine.use_cases.comparison import ComparisonOutcome
from smart_buffet.modules.optimizer.engine.use_cases.eligibility import ExclusionReason
from smart_buffet.modules.optimizer.engine.use_cases.evaluation import (
    DataGap,
    MealAssumptions,
    Verdict,
)
from smart_buffet.modules.optimizer.engine.use_cases.questions import Priority, QuestionTopic
from smart_buffet.modules.optimizer.service import Changes, TicketRequest
from smart_buffet.shared.models import MAX_PRICE, AllergenGroup, Confidence, Provenance
from smart_buffet.shared.schema import (
    ApiModel,
    HttpModel,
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

    def ticket(self) -> TicketRequest:
        return replace(super().ticket(), answered=frozenset(self.answered))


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


# -- Calculation results ----------------------------------------------------------------------


class RestaurantRef(HttpModel):
    id: str
    name: str
    is_sample: bool = Field(description="Dữ liệu mẫu, hư cấu; giao diện phải nói rõ")


class TierRef(HttpModel):
    id: str
    name: str
    list_price: int


class GapOut(HttpModel):
    code: DataGap
    message: str


class ValueRangeOut(HttpModel):
    low: int
    base: int
    high: int


class GramsOut(HttpModel):
    """Một mức cho mỗi kịch bản giá; `null` là không đạt trong mức ăn được xét."""

    low: int | None
    base: int | None
    high: int | None


class SensitivityOut(HttpModel):
    down_percent: float | None
    verdict_after_down: Verdict | None
    up_percent: float | None
    verdict_after_up: Verdict | None


class PriceSourceOut(HttpModel):
    provenance: Provenance
    label: str | None
    url: str | None
    observed_on: date | None
    confidence: Confidence


class MenuItemOut(HttpModel):
    dish_id: str
    dish_name: str
    portions: int
    edible_g: int
    reference_value: int
    price_source: PriceSourceOut
    portion_basis: Provenance


class NotUsableOut(HttpModel):
    dish_id: str
    dish_name: str
    reason: ExclusionReason
    message: str


class EvaluationOut(HttpModel):
    style: EatingStyle
    verdict: Verdict
    verdict_label: str
    gaps: list[GapOut] = Field(description="Vì sao chưa kết luận được")
    provisional: bool = Field(
        description="`true`: các số chỉ tính trên món đủ thông tin, không phải kết quả"
    )
    near_threshold: bool
    capacity_g: int
    payable_price: int
    reference_value: ValueRangeOut | None = Field(
        description="`null` khi chưa có món nào dùng được, không phải 0"
    )
    margin: int | None
    break_even_g: GramsOut = Field(description="Điểm hòa vốn ổn định")
    first_break_even_g: GramsOut = Field(
        description="Điểm hòa vốn đầu tiên, chỉ hiện trong phân tích chuyên sâu"
    )
    sensitivity: SensitivityOut | None = Field(
        description="Mức đổi của mọi giá nguyên liệu làm đổi kết luận"
    )
    menu: list[MenuItemOut]
    not_usable: list[NotUsableOut]
    notes: list[str] = Field(description="Lưu ý phải hiện cùng kết quả")


class StyleSummaryOut(HttpModel):
    """Các số là `null` khi cách ăn này chưa đủ dữ liệu."""

    style: EatingStyle
    verdict: Verdict
    verdict_label: str
    reference_value: ValueRangeOut | None
    margin: int | None
    break_even_g: GramsOut | None


class QuestionOut(HttpModel):
    topic: QuestionTopic
    priority: Priority
    dish_ids: list[str]
    text: str


class NotChosenOut(HttpModel):
    dish_id: str
    dish_name: str
    value_change_if_included: int | None = Field(description="`null`: một phần không vừa")


class AdviceOut(HttpModel):
    restaurant: RestaurantRef
    tier: TierRef
    evaluation: EvaluationOut
    other_styles: list[StyleSummaryOut]
    questions: list[QuestionOut] = Field(description="Câu ảnh hưởng nhất đứng đầu")
    not_chosen: list[NotChosenOut]


class EvaluationsOut(HttpModel):
    restaurant: RestaurantRef
    tier: TierRef
    evaluations: list[EvaluationOut] = Field(
        description="Cả ba cách ăn: cách đang chọn đứng đầu, rồi tới Giá trị cao nhất"
    )


class ComparisonReferenceOut(HttpModel):
    outcome: ComparisonOutcome
    first: StyleSummaryOut
    second: StyleSummaryOut


class ComparisonOut(HttpModel):
    restaurant: RestaurantRef
    outcome: ComparisonOutcome
    first: EvaluationOut
    second: EvaluationOut
    reference: ComparisonReferenceOut | None = Field(
        description="Cùng phép so sánh theo Giá trị cao nhất; `null` khi đang chọn chính nó"
    )


class WhatIfReferenceOut(HttpModel):
    before: StyleSummaryOut
    after: StyleSummaryOut


class WhatIfOut(HttpModel):
    restaurant: RestaurantRef
    before: EvaluationOut
    after: EvaluationOut
    reference: WhatIfReferenceOut | None
