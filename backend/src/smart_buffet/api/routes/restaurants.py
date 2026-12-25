"""Restaurants, ticket tiers, dishes and allergen answers."""

from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Path, Query, Request, Response

from smart_buffet.api.dependencies import Editor, Restaurants
from smart_buffet.api.schemas import (
    AllergenAnswerIn,
    DishesIn,
    DishOut,
    DishPatch,
    ErrorOut,
    Id,
    ImportedDishOut,
    ImportOut,
    RestaurantIn,
    RestaurantOut,
    RestaurantPageOut,
    TierIn,
    TierOut,
)
from smart_buffet.domain.models import AllergenGroup

router = APIRouter(prefix="/restaurants", tags=["Nhà hàng"])

RestaurantId = Annotated[Id, Path(examples=["mau"])]
DishId = Annotated[Id, Path(examples=["muc"])]
NOT_FOUND: dict[int | str, dict[str, Any]] = {404: {"model": ErrorOut}}
CONFLICT: dict[int | str, dict[str, Any]] = {409: {"model": ErrorOut}}


@router.get("", summary="Danh sách nhà hàng, xếp theo tên")
def list_restaurants(
    restaurants: Restaurants,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0, le=1_000_000)] = 0,
) -> RestaurantPageOut:
    return RestaurantPageOut.of(restaurants.summaries(limit, offset), limit, offset)


@router.post("", status_code=201, responses=CONFLICT, summary="Tạo nhà hàng")
def create_restaurant(
    body: RestaurantIn, editor: Editor, request: Request, response: Response
) -> RestaurantOut:
    """Tên nhà hàng không được trùng."""
    restaurant = editor.create_restaurant(body.name)
    response.headers["Location"] = request.app.url_path_for(
        "get_restaurant", restaurant_id=restaurant.id
    )
    return RestaurantOut.of(restaurant)


@router.get("/{restaurant_id}", responses=NOT_FOUND, summary="Hạng vé và thực đơn")
def get_restaurant(restaurant_id: RestaurantId, restaurants: Restaurants) -> RestaurantOut:
    return RestaurantOut.of(restaurants.get(restaurant_id))


@router.post(
    "/{restaurant_id}/tiers",
    status_code=201,
    responses={**NOT_FOUND, **CONFLICT},
    summary="Tạo hạng vé",
)
def create_tier(restaurant_id: RestaurantId, body: TierIn, editor: Editor) -> TierOut:
    return TierOut.of(editor.add_tier(restaurant_id, **body.model_dump()))


@router.post(
    "/{restaurant_id}/dishes",
    responses={**NOT_FOUND, **CONFLICT},
    summary="Lưu các món đã xem trước hoặc nhập tay",
)
def save_dishes(restaurant_id: RestaurantId, body: DishesIn, editor: Editor) -> ImportOut:
    """Lưu tất cả hoặc không lưu gì.

    Món trùng tên mà chưa chọn cách xử lý thì trả 409 `duplicate_dishes` kèm danh sách, không
    món nào bị ghi đè. Gửi lại với `on_duplicate` cho từng món.
    """
    results = editor.import_dishes(restaurant_id, [dish.entry() for dish in body.dishes])
    return ImportOut(
        results=[
            ImportedDishOut(outcome=r.outcome, dish_id=r.dish_id, changed=list(r.changed))
            for r in results
        ]
    )


@router.patch(
    "/{restaurant_id}/dishes/{dish_id}",
    responses={**NOT_FOUND, **CONFLICT},
    summary="Sửa món",
)
def update_dish(
    restaurant_id: RestaurantId, dish_id: DishId, body: DishPatch, editor: Editor
) -> DishOut:
    """Đổi tên hoặc nhóm thì các câu trả lời dị ứng cũ mất hiệu lực, trừ "có"."""
    return DishOut.of(editor.update_dish(restaurant_id, dish_id, body.changes()))


@router.delete(
    "/{restaurant_id}/dishes/{dish_id}", status_code=204, responses=NOT_FOUND, summary="Xóa món"
)
def delete_dish(restaurant_id: RestaurantId, dish_id: DishId, editor: Editor) -> None:
    editor.remove_dish(restaurant_id, dish_id)


@router.put(
    "/{restaurant_id}/dishes/{dish_id}/allergens/{group}",
    responses={**NOT_FOUND, **CONFLICT},
    summary="Ghi câu trả lời của nhà hàng về một chất gây dị ứng",
)
def record_allergen_answer(
    restaurant_id: RestaurantId,
    dish_id: DishId,
    group: AllergenGroup,
    body: AllergenAnswerIn,
    editor: Editor,
) -> DishOut:
    """Chỉ ghi điều nhà hàng nói về món, không ghi ai hỏi.

    Món đã biết là có chất đó thì không nhận câu trả lời ngược lại (409). Món đã đổi tên hoặc
    nhóm so với `asked_name`, `asked_group` thì cũng trả 409, phải hỏi lại.
    """
    dish = editor.record_allergen_answer(
        restaurant_id,
        dish_id,
        group,
        body.status,
        asked_name=body.asked_name,
        asked_group=body.asked_group,
    )
    return DishOut.of(dish)
