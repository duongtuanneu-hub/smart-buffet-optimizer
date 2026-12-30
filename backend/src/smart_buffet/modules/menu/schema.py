"""HTTP requests and responses for menu operations."""

from __future__ import annotations

from datetime import date
from typing import Any, Literal

from pydantic import ConfigDict, Field, model_validator

from smart_buffet.modules.menu.csv_menu import CsvMenu
from smart_buffet.modules.menu.models import Restaurant
from smart_buffet.modules.menu.ports import SummaryPage
from smart_buffet.modules.menu.service import (
    ERASABLE_FIELDS,
    MAX_DISHES,
    DishChanges,
    DishEntry,
    DuplicateAction,
    ImportedDish,
    ImportOutcome,
)
from smart_buffet.shared.models import (
    AllergenGroup,
    AllergenStatus,
    Confidence,
    Dish,
    DishGroup,
    PriceReference,
    Provenance,
    TicketTier,
)
from smart_buffet.shared.schema import (
    ApiModel,
    Id,
    Name,
    Percent,
    Portion,
    Portions,
    Price,
    Ratio,
    example,
)

KnownStatus = Literal[
    AllergenStatus.CONTAINS, AllergenStatus.NOT_REPORTED, AllergenStatus.UNANSWERED
]


def _only_erasable_null(schema: dict[str, Any]) -> None:
    """The contract must not offer a null that the API refuses."""
    schema["examples"] = [{"price_per_kg": 720000, "precooked_price_per_kg": None}]
    for name, field in schema["properties"].items():
        if name not in ERASABLE_FIELDS:
            field["anyOf"] = [kind for kind in field["anyOf"] if kind != {"type": "null"}]


# -- Stored data: requests ---------------------------------------------------------------------


class RestaurantIn(ApiModel):
    model_config = example({"name": "Buffet Ví Dụ"})
    name: Name


class TierIn(ApiModel):
    model_config = example({"name": "Premium", "list_price": 625000, "tax_percent": 8})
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
    model_config = example(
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
    model_config = example({"status": "not_reported"})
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

    @classmethod
    def of(cls, results: tuple[ImportedDish, ...]) -> ImportOut:
        return cls(
            results=[
                ImportedDishOut(outcome=r.outcome, dish_id=r.dish_id, changed=list(r.changed))
                for r in results
            ]
        )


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
