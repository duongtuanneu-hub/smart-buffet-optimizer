"""Shapes of requests, and of what is stored. Results of calculations are in results.py."""

from __future__ import annotations

from datetime import date
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from smart_buffet.application.advisor import Changes, TicketRequest
from smart_buffet.application.menu_editor import (
    ERASABLE_FIELDS,
    MAX_DISHES,
    DishChanges,
    DishEntry,
    DuplicateAction,
    ImportOutcome,
)
from smart_buffet.application.ports import SummaryPage
from smart_buffet.domain.models import (
    MAX_NAME_LENGTH,
    MAX_PRICE,
    AllergenGroup,
    AllergenStatus,
    Confidence,
    DinerProfile,
    Dish,
    DishGroup,
    PriceReference,
    Provenance,
    Restaurant,
    TicketTier,
)
from smart_buffet.engine.evaluation import MealAssumptions
from smart_buffet.engine.policy import DEFAULT_POLICY, EatingStyle
from smart_buffet.engine.questions import QuestionTopic
from smart_buffet.infrastructure.csv_menu import CsvMenu

Id = Annotated[str, Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")]
Name = Annotated[str, Field(min_length=1, max_length=MAX_NAME_LENGTH)]
Price = Annotated[int, Field(strict=True, ge=1, le=MAX_PRICE, description="đồng")]
Percent = Annotated[float, Field(strict=True, ge=0, le=100, description="8 nghĩa là 8%")]
Portion = Annotated[
    float, Field(strict=True, gt=0, le=5000, description="Gram khi mua, gồm cả vỏ và xương")
]
Ratio = Annotated[float, Field(strict=True, gt=0, le=1, description="Phần ăn được, 1 là tất cả")]
Portions = Annotated[int, Field(strict=True, ge=1, le=100)]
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
KnownStatus = Literal[
    AllergenStatus.CONTAINS, AllergenStatus.NOT_REPORTED, AllergenStatus.UNANSWERED
]


class ApiModel(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


def _only_erasable_null(schema: dict[str, Any]) -> None:
    """The contract must not offer a null that the API refuses."""
    schema["examples"] = [{"price_per_kg": 720000, "precooked_price_per_kg": None}]
    for name, field in schema["properties"].items():
        if name not in ERASABLE_FIELDS:
            field["anyOf"] = [kind for kind in field["anyOf"] if kind != {"type": "null"}]


def _example(value: dict[str, Any]) -> ConfigDict:
    return ConfigDict(json_schema_extra={"examples": [value]})


# -- Stored data: requests ---------------------------------------------------------------------


class RestaurantIn(ApiModel):
    model_config = _example({"name": "Buffet Ví Dụ"})
    name: Name


class TierIn(ApiModel):
    model_config = _example({"name": "Premium", "list_price": 625000, "tax_percent": 8})
    name: Name
    list_price: Price
    surcharge_percent: Percent = 0
    tax_percent: Percent = 0
    dish_ids: list[Id] = Field(default=[], max_length=MAX_DISHES, description="Món đã lưu")


class DishIn(ApiModel):
    name: Name
    group: DishGroup
    price_per_kg: Price | None = Field(default=None, description="Bỏ trống nếu chưa biết")
    precooked_price_per_kg: Price | None = Field(
        default=None, description="Giá của cùng món khi mua loại chế biến sẵn"
    )
    portion_g: Portion | None = None
    edible_ratio: Ratio | None = Field(default=None, description="Bỏ trống thì tính là 1")
    max_portions: Portions | None = None
    tier_ids: list[Id] = Field(default=[], max_length=50, description="Các hạng vé có món này")
    on_duplicate: DuplicateAction = Field(
        default=DuplicateAction.REPORT,
        description="Khi nhà hàng đã có món cùng tên: `report` báo 409 và không lưu gì; `skip` "
        "giữ món cũ; `update` sửa món cũ, ô bỏ trống giữ giá trị cũ; `create` tạo món khác, "
        "cần `new_name`",
    )
    new_name: Name | None = None

    def entry(self) -> DishEntry:
        return DishEntry(**self.model_dump())


class DishesIn(ApiModel):
    model_config = _example(
        {
            "dishes": [
                {
                    "name": "Ghẹ hấp",
                    "group": "crustacean",
                    "price_per_kg": 769000,
                    "portion_g": 125,
                    "edible_ratio": 0.35,
                }
            ]
        }
    )
    dishes: list[DishIn] = Field(min_length=1, max_length=MAX_DISHES)


class DishPatch(ApiModel):
    """Trường không gửi giữ nguyên. Gửi `null` là xóa, chỉ với `price_per_kg`,
    `precooked_price_per_kg`, `portion_g` và `max_portions`. Giá mới là giá do bạn nhập; giá không
    đổi giữ nguyên nguồn."""

    model_config = ConfigDict(json_schema_extra=_only_erasable_null)
    name: Name | None = None
    group: DishGroup | None = None
    price_per_kg: Price | None = None
    precooked_price_per_kg: Price | None = None
    portion_g: Portion | None = None
    edible_ratio: Ratio | None = None
    max_portions: Portions | None = None
    tier_ids: list[Id] | None = Field(
        default=None, max_length=50, description="Toàn bộ hạng vé có món này, thay danh sách cũ"
    )

    @model_validator(mode="after")
    def _says_something(self) -> DishPatch:
        if not self.model_fields_set:
            raise ValueError("send at least one field, and leave out what should stay the same")
        if refused := self._erased() - ERASABLE_FIELDS:
            raise ValueError(f"null erases a value, which is not possible for {min(refused)}")
        return self

    def _erased(self) -> frozenset[str]:
        return frozenset(name for name in self.model_fields_set if getattr(self, name) is None)

    def changes(self) -> DishChanges:
        return DishChanges(**self.model_dump(), erase=self._erased())


class AllergenAnswerIn(ApiModel):
    model_config = _example({"status": "not_reported"})
    status: KnownStatus = Field(
        description="`contains` có; `not_reported` nhà hàng nói không dùng, vẫn có thể nhiễm "
        "chéo; `unanswered` nhà hàng không trả lời được"
    )
    asked_name: Name | None = Field(
        default=None,
        description="Tên món lúc hỏi. Nên luôn gửi: món đã bị đổi tên thì câu trả lời bị từ chối "
        "(409), không gán nhầm cho món mới",
    )
    asked_group: DishGroup | None = Field(
        default=None, description="Nhóm món lúc hỏi, dùng như `asked_name`"
    )


# -- Stored data: responses --------------------------------------------------------------------


class RestaurantSummaryOut(ApiModel):
    id: str
    name: str
    is_sample: bool = Field(description="Dữ liệu mẫu, hư cấu")
    tier_count: int
    dish_count: int


class RestaurantPageOut(ApiModel):
    items: list[RestaurantSummaryOut]
    total: int
    limit: int
    offset: int

    @classmethod
    def of(cls, page: SummaryPage, limit: int, offset: int) -> RestaurantPageOut:
        items = [
            RestaurantSummaryOut(
                id=item.id,
                name=item.name,
                is_sample=item.is_sample,
                tier_count=item.tier_count,
                dish_count=item.dish_count,
            )
            for item in page.items
        ]
        return cls(items=items, total=page.total, limit=limit, offset=offset)


class PriceOut(ApiModel):
    price_per_kg: int
    provenance: Provenance
    confidence: Confidence
    source_label: str | None
    source_url: str | None
    observed_on: date | None

    @classmethod
    def of(cls, price: PriceReference | None) -> PriceOut | None:
        if price is None:
            return None
        return cls(
            price_per_kg=price.price_per_kg,
            provenance=price.provenance,
            confidence=price.confidence,
            source_label=price.source_label,
            source_url=price.source_url,
            observed_on=price.observed_on,
        )


class DishOut(ApiModel):
    id: str
    name: str
    group: DishGroup
    classification_confirmed: bool
    price: PriceOut | None
    precooked_price: PriceOut | None
    portion_g: float | None
    portion_basis: Provenance
    edible_ratio: float
    max_portions: int | None
    allergens: dict[AllergenGroup, KnownStatus] = Field(
        description="Chất không có trong danh sách là chưa xác minh, không phải là không có"
    )

    @classmethod
    def of(cls, dish: Dish) -> DishOut:
        known = {group: dish.allergen_status(group) for group in AllergenGroup}
        return cls(
            id=dish.id,
            name=dish.name,
            group=dish.group,
            classification_confirmed=dish.classification_confirmed,
            price=PriceOut.of(dish.price),
            precooked_price=PriceOut.of(dish.precooked_price),
            portion_g=dish.portion_g,
            portion_basis=dish.portion_provenance,
            edible_ratio=dish.edible_ratio,
            max_portions=dish.max_portions,
            allergens={g: s for g, s in known.items() if s is not AllergenStatus.UNVERIFIED},
        )


class TierOut(ApiModel):
    id: str
    name: str
    list_price: int
    surcharge_percent: float
    tax_percent: float
    payable_price: int = Field(description="Giá phải trả, đã gồm phụ thu và thuế")
    dish_ids: list[str]

    @classmethod
    def of(cls, tier: TicketTier) -> TierOut:
        return cls(
            id=tier.id,
            name=tier.name,
            list_price=tier.list_price,
            surcharge_percent=tier.surcharge_percent,
            tax_percent=tier.tax_percent,
            payable_price=tier.payable_price,
            dish_ids=list(tier.dish_ids),
        )


class RestaurantOut(ApiModel):
    id: str
    name: str
    is_sample: bool
    tiers: list[TierOut]
    dishes: list[DishOut]

    @classmethod
    def of(cls, restaurant: Restaurant) -> RestaurantOut:
        return cls(
            id=restaurant.id,
            name=restaurant.name,
            is_sample=restaurant.is_sample,
            tiers=[TierOut.of(tier) for tier in restaurant.tiers],
            dishes=[DishOut.of(dish) for dish in restaurant.dishes],
        )


class ImportedDishOut(ApiModel):
    outcome: ImportOutcome
    dish_id: str
    changed: list[str]


class ImportOut(ApiModel):
    results: list[ImportedDishOut] = Field(description="Cùng thứ tự với danh sách gửi lên")


# -- CSV preview -------------------------------------------------------------------------------


class PreviewDishOut(ApiModel):
    """Bỏ `line` thì gửi thẳng được vào `POST /restaurants/{id}/dishes`."""

    line: int
    name: str
    group: DishGroup
    price_per_kg: int | None
    portion_g: float | None
    edible_ratio: float | None


class RowErrorOut(ApiModel):
    line: int
    column: str | None
    message: str


class RepeatedRowOut(ApiModel):
    line: int
    name: str


class CsvPreviewOut(ApiModel):
    dishes: list[PreviewDishOut]
    errors: list[RowErrorOut] = Field(description="Dòng sai, không nằm trong `dishes`")
    duplicates: list[RepeatedRowOut] = Field(description="Dòng trùng tên với dòng phía trên")

    @classmethod
    def of(cls, menu: CsvMenu) -> CsvPreviewOut:
        return cls(
            dishes=[
                PreviewDishOut(
                    line=menu.rows[dish.id].line,
                    name=dish.name,
                    group=dish.group,
                    price_per_kg=None if dish.price is None else dish.price.price_per_kg,
                    portion_g=dish.portion_g,
                    edible_ratio=dish.edible_ratio if menu.rows[dish.id].has_ratio else None,
                )
                for dish in menu.dishes
            ],
            errors=[
                RowErrorOut(line=e.line, column=e.column or None, message=e.message)
                for e in menu.errors
            ],
            duplicates=[
                RepeatedRowOut(line=menu.rows[dish.id].line, name=dish.name)
                for dish in menu.duplicates
            ],
        )


# -- Calculations: requests --------------------------------------------------------------------


class ProfileIn(ApiModel):
    """Người ăn. Chỉ dùng cho một request, không lưu và không ghi log."""

    capacity_g: Capacity
    allergens: list[AllergenGroup] = Field(default=[], max_length=len(AllergenGroup))
    avoided_dish_ids: list[Id] = Field(default=[], max_length=MAX_DISHES)
    stars: Stars = {}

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
    model_config = _example(_TICKET)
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
    model_config = _example({**_TICKET, "other_tier_id": "standard"})
    other_tier_id: Id


class ChangesIn(ApiModel):
    """Trường bỏ trống giữ nguyên."""

    capacity_g: Capacity | None = None
    payable_price: Annotated[int, Field(strict=True, ge=1, le=10 * MAX_PRICE)] | None = None
    style: EatingStyle | None = None
    max_portions: MaxPortions | None = None
    precooked: Annotated[bool, Field(strict=True)] | None = None
    stars: Stars = {}

    def changes(self) -> Changes:
        return Changes(**self.model_dump())


class WhatIfIn(EvaluationsIn):
    model_config = _example({**_TICKET, "changes": {"capacity_g": 300, "payable_price": 500000}})
    changes: ChangesIn


# -- Errors and health -------------------------------------------------------------------------


class ConflictOut(ApiModel):
    index: int = Field(description="Vị trí của món trong danh sách gửi lên, từ 0")
    existing_dish_id: str | None = Field(
        description="`null` khi món trùng với một món khác trong chính request"
    )
    existing_name: str
    would_change: list[str] = Field(description="Các trường sẽ đổi nếu chọn `update`")
    answers_to_ask_again: list[AllergenGroup] = Field(
        description="Câu trả lời dị ứng sẽ mất hiệu lực nếu chọn `update`"
    )


class ErrorDetail(ApiModel):
    code: str
    field: str | None
    message: str
    conflicts: list[ConflictOut] = Field(default=[], description="Chỉ có với `duplicate_dishes`")


class ErrorOut(ApiModel):
    error: ErrorDetail


class HealthOut(ApiModel):
    status: Literal["ok"]
    version: str


def _field_names(model: type[BaseModel]) -> set[str]:
    names = set(model.model_fields)
    for child in model.__subclasses__():
        names |= _field_names(child)
    return names


# Names that may appear in an error, because this application chose them.
FIELD_NAMES = frozenset(
    _field_names(ApiModel) | {"restaurant_id", "dish_id", "limit", "offset", "file"}
)
