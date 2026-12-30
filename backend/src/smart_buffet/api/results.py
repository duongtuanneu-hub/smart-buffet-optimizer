"""Shapes of calculation results. The contents come from presentation.py, for the web and `--json`.

FastAPI checks every answer against these models, so the two cannot drift apart unnoticed.
"""

from __future__ import annotations

from datetime import date

from pydantic import Field

from smart_buffet.engine.comparison import ComparisonOutcome
from smart_buffet.engine.eligibility import ExclusionReason
from smart_buffet.engine.evaluation import DataGap, Verdict
from smart_buffet.engine.policy import EatingStyle
from smart_buffet.engine.questions import Priority, QuestionTopic
from smart_buffet.shared.models import Confidence, Provenance
from smart_buffet.shared.schema import HttpModel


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
