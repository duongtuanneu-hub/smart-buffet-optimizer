"""Is the ticket worth it? Nothing here stores or logs the diner.

POST although nothing changes: allergies must not end up in an address or a log.
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter

from smart_buffet import presentation as show
from smart_buffet.api.dependencies import advisor_for
from smart_buffet.api.results import AdviceOut, ComparisonOut, EvaluationsOut, WhatIfOut
from smart_buffet.api.schemas import AdviceIn, ComparisonIn, EvaluationsIn, WhatIfIn
from smart_buffet.modules.menu.dependencies import Restaurants
from smart_buffet.shared.schema import ErrorOut

router = APIRouter(tags=["Tính toán"], responses={404: {"model": ErrorOut}})


@router.post("/advice", response_model=AdviceOut, summary="Kết luận đầy đủ cho một vé")
def advice(body: AdviceIn, restaurants: Restaurants) -> dict[str, Any]:
    """Kết luận, thực đơn, hai cách ăn còn lại, câu nên hỏi nhà hàng và vì sao không chọn món.

    "Chưa đủ dữ liệu" và "Không đáng" là kết quả bình thường. Khi còn món chưa hỏi dị ứng, đã thử
    từng món và tất cả cùng lúc, không thử mọi nhóm món.
    """
    _, advisor = advisor_for(restaurants, body.restaurant_id)
    return show.advice_json(advisor.advise(body.ticket()))


@router.post(
    "/evaluations", response_model=EvaluationsOut, summary="Cả ba cách ăn, cho thanh kéo sức ăn"
)
def evaluations(body: EvaluationsIn, restaurants: Restaurants) -> dict[str, Any]:
    """Như `/advice` nhưng không có câu hỏi và giải thích, nên nhanh hơn."""
    restaurant, advisor = advisor_for(restaurants, body.restaurant_id)
    results = advisor.evaluate_styles(body.ticket())
    return show.evaluations_json(restaurant, restaurant.tier(body.tier_id), results)


@router.post("/comparisons", response_model=ComparisonOut, summary="So hai hạng vé")
def comparisons(body: ComparisonIn, restaurants: Restaurants) -> dict[str, Any]:
    restaurant, advisor = advisor_for(restaurants, body.restaurant_id)
    result, reference = advisor.compare_with_reference(body.ticket(), body.other_tier_id)
    return show.comparison_json(result, restaurant, reference)


@router.post("/what-ifs", response_model=WhatIfOut, summary="Thử thay đổi, không lưu gì")
def what_ifs(body: WhatIfIn, restaurants: Restaurants) -> dict[str, Any]:
    restaurant, advisor = advisor_for(restaurants, body.restaurant_id)
    result, reference = advisor.what_if_with_reference(body.ticket(), body.changes.changes())
    return show.what_if_json(result, restaurant, reference)
