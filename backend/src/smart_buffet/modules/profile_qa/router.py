"""Restaurant statements about ingredients."""

from __future__ import annotations

from fastapi import APIRouter

from smart_buffet.modules.menu.dependencies import DishId, RestaurantId, Restaurants
from smart_buffet.modules.menu.schema import DishOut
from smart_buffet.modules.profile_qa import service
from smart_buffet.modules.profile_qa.schema import AllergenAnswerIn
from smart_buffet.shared.models import AllergenGroup
from smart_buffet.shared.schema import ErrorOut

router = APIRouter(prefix="/restaurants", tags=["Nhà hàng"])


@router.put(
    "/{restaurant_id}/dishes/{dish_id}/allergens/{group}",
    responses={404: {"model": ErrorOut}, 409: {"model": ErrorOut}},
    summary="Ghi câu trả lời của nhà hàng về một chất gây dị ứng",
)
def record_allergen_answer(
    restaurant_id: RestaurantId,
    dish_id: DishId,
    group: AllergenGroup,
    body: AllergenAnswerIn,
    restaurants: Restaurants,
) -> DishOut:
    """Chỉ ghi điều nhà hàng nói về món, không ghi ai hỏi.

    Món đã biết là có chất đó thì không nhận câu trả lời ngược lại (409). Món đã đổi tên hoặc
    nhóm so với `asked_name`, `asked_group` thì cũng trả 409, phải hỏi lại.
    """
    dish = service.record_allergen_answer(
        restaurants,
        restaurant_id,
        dish_id,
        group,
        body.status,
        asked_name=body.asked_name,
        asked_group=body.asked_group,
    )
    return DishOut.of(dish)
