"""Is the ticket worth it? Nothing here stores or logs the diner.

POST although nothing changes: allergies must not end up in an address or a log.
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter

from smart_buffet.modules.menu.dependencies import Restaurants
from smart_buffet.modules.optimizer import presentation as show
from smart_buffet.modules.optimizer.schema import (
    AdviceIn,
    AdviceOut,
    ComparisonIn,
    ComparisonOut,
    EvaluationsIn,
    EvaluationsOut,
    WhatIfIn,
    WhatIfOut,
)
from smart_buffet.modules.optimizer.service import TicketAdvisor
from smart_buffet.shared.schema import ErrorOut

router = APIRouter(tags=["Tính toán"], responses={404: {"model": ErrorOut}})


@router.post("/advice", response_model=AdviceOut, summary="Kết luận đầy đủ cho một vé")
def advice(body: AdviceIn, restaurants: Restaurants) -> dict[str, Any]:
    """Kết luận, thực đơn, hai cách ăn còn lại, câu nên hỏi nhà hàng và vì sao không chọn món.

    "Chưa đủ dữ liệu" và "Không đáng" là kết quả bình thường. Khi còn món chưa hỏi dị ứng, đã thử
    từng món và tất cả cùng lúc, không thử mọi nhóm món.
    """
    return show.advice_json(TicketAdvisor(restaurants).advise(body.ticket()))


@router.post(
    "/evaluations", response_model=EvaluationsOut, summary="Cả ba cách ăn, cho thanh kéo sức ăn"
)
def evaluations(body: EvaluationsIn, restaurants: Restaurants) -> dict[str, Any]:
    """Như `/advice` nhưng không có câu hỏi và giải thích, nên nhanh hơn."""
    analysis = TicketAdvisor(restaurants).for_ticket(body.ticket())
    return show.evaluations_json(analysis.restaurant, analysis.tier, analysis.evaluate_styles())


@router.post("/comparisons", response_model=ComparisonOut, summary="So hai hạng vé")
def comparisons(body: ComparisonIn, restaurants: Restaurants) -> dict[str, Any]:
    analysis = TicketAdvisor(restaurants).for_ticket(body.ticket())
    result, reference = analysis.compare_with_reference(body.other_tier_id)
    return show.comparison_json(result, analysis.restaurant, reference)


@router.post("/what-ifs", response_model=WhatIfOut, summary="Thử thay đổi, không lưu gì")
def what_ifs(body: WhatIfIn, restaurants: Restaurants) -> dict[str, Any]:
    analysis = TicketAdvisor(restaurants).for_ticket(body.ticket())
    result, reference = analysis.what_if_with_reference(body.changes.changes())
    return show.what_if_json(result, analysis.restaurant, reference)
