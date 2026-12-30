"""Common HTTP types, health response and safe error fields."""

from __future__ import annotations

from functools import cache
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from smart_buffet.shared.models import (
    MAX_NAME_LENGTH,
    MAX_PRICE,
    AllergenGroup,
)

Id = Annotated[str, Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")]
Name = Annotated[str, Field(min_length=1, max_length=MAX_NAME_LENGTH)]
Price = Annotated[int, Field(strict=True, ge=1, le=MAX_PRICE, description="đồng")]
Percent = Annotated[float, Field(strict=True, ge=0, le=100, description="8 nghĩa là 8%")]
Portion = Annotated[
    float, Field(strict=True, gt=0, le=5000, description="Gram khi mua, gồm cả vỏ và xương")
]
Ratio = Annotated[float, Field(strict=True, gt=0, le=1, description="Phần ăn được, 1 là tất cả")]
Portions = Annotated[int, Field(strict=True, ge=1, le=100)]


class HttpModel(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class ApiModel(HttpModel):
    """Fields eligible for validation errors. Calculation results use HttpModel directly."""


def example(value: dict[str, Any]) -> ConfigDict:
    return ConfigDict(json_schema_extra={"examples": [value]})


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


@cache
def field_names() -> frozenset[str]:
    """Resolve after the route modules have registered all request and response types."""
    return frozenset(
        _field_names(ApiModel) | {"restaurant_id", "dish_id", "limit", "offset", "file"}
    )
