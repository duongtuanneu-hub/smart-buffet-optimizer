"""Only the restaurant's answer and the dish identity at question time."""

from __future__ import annotations

from pydantic import Field

from smart_buffet.modules.menu.schema import KnownStatus
from smart_buffet.shared.models import DishGroup
from smart_buffet.shared.schema import ApiModel, Name, example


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
