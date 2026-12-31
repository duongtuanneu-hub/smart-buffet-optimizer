"""Vietnamese wording and JSON shapes for results. No calculation happens here."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from smart_buffet.modules.menu.models import Restaurant
from smart_buffet.modules.optimizer.engine.domain.policy import EatingStyle
from smart_buffet.modules.optimizer.engine.use_cases.comparison import Comparison, ComparisonOutcome
from smart_buffet.modules.optimizer.engine.use_cases.eligibility import (
    DishStatus,
    Eligibility,
    ExclusionReason,
)
from smart_buffet.modules.optimizer.engine.use_cases.evaluation import (
    BreakEven,
    DataGap,
    Evaluation,
    Verdict,
)
from smart_buffet.modules.optimizer.engine.use_cases.questions import (
    Priority,
    Question,
    QuestionTopic,
)
from smart_buffet.modules.optimizer.service import Advice, NotChosen, WhatIf
from smart_buffet.shared.models import (
    AllergenGroup,
    Confidence,
    Dish,
    PriceReference,
    Provenance,
    TicketTier,
)

VERDICTS = {
    Verdict.WORTH_IT: "Đáng",
    Verdict.LEANING_WORTH_IT: "Nghiêng về đáng",
    Verdict.LEANING_NOT_WORTH_IT: "Nghiêng về không đáng",
    Verdict.NOT_WORTH_IT: "Không đáng",
    Verdict.INSUFFICIENT_DATA: "Chưa đủ dữ liệu",
}
STYLES = {
    EatingStyle.MAX_VALUE: "Giá trị cao nhất",
    EatingStyle.BALANCED: "Cân bằng",
    EatingStyle.PERSONALIZED: "Theo sở thích",
}
ALLERGENS = {
    AllergenGroup.CRUSTACEANS: "giáp xác",
    AllergenGroup.MOLLUSCS: "nhuyễn thể",
    AllergenGroup.FISH: "cá",
    AllergenGroup.EGGS: "trứng",
    AllergenGroup.MILK: "sữa",
    AllergenGroup.GLUTEN: "gluten",
    AllergenGroup.PEANUTS: "đậu phộng",
    AllergenGroup.SOYBEANS: "đậu nành",
    AllergenGroup.NUTS: "các loại hạt",
    AllergenGroup.SESAME: "mè",
    AllergenGroup.CELERY: "cần tây",
    AllergenGroup.MUSTARD: "mù tạt",
    AllergenGroup.SULPHITES: "sulphite",
    AllergenGroup.LUPIN: "đậu lupin",
}
CONFIDENCES = {
    Confidence.LOW: "thấp",
    Confidence.MEDIUM: "trung bình",
    Confidence.HIGH: "cao",
}
PRIORITIES = {Priority.HIGH: "Cao", Priority.MEDIUM: "Trung bình", Priority.LOW: "Thấp"}
GAPS = {
    DataGap.EMPTY_MENU: "Thực đơn chưa có món nào.",
    DataGap.ALLERGENS_UNVERIFIED: "{unverified} món chưa hỏi nhà hàng về dị ứng; "
    "câu trả lời có thể làm đổi kết luận.",
    DataGap.ALLERGENS_UNANSWERED: "{unanswered} món nhà hàng không trả lời được về dị ứng.",
    DataGap.TOO_FEW_VALUED_DISHES: "Quá nhiều món chưa có giá, khối lượng "
    "hoặc phân loại đã xác nhận.",
    DataGap.CAPACITY_NOT_FILLED: "Các món đủ dữ liệu chưa lấp được sức ăn đã chọn.",
}
ALLERGY_REMINDER = (
    "Hỏi lại nhà hàng về thành phần và nguy cơ nhiễm chéo. Kết quả này không khẳng định món nào "
    "dùng được cho người dị ứng."
)
VALUE_NOTE = (
    "Chỉ so giá trị nguyên liệu tham chiếu với giá vé, chưa xét phục vụ hay trải nghiệm. "
    "Sức ăn, khối lượng phần và tỷ lệ ăn được là giả định, trừ số bạn tự nhập."
)
SAMPLE_NOTE = (
    "Đây là dữ liệu mẫu: nhà hàng, thực đơn, giá vé và câu trả lời về dị ứng đều là hư cấu; "
    "giá nguyên liệu chưa được duyệt. Đừng dùng để quyết định mua vé thật."
)
LIVE_NOTE = "Có món tính theo giá hàng sống. Nếu là hàng hấp sẵn, giá trị thấp hơn."


def money(amount: float) -> str:
    """Rounded to a thousand đồng: finer digits would pretend to a precision we do not have."""
    return f"{round(amount / 1000) * 1000:,}".replace(",", ".") + "đ"


def exact_money(amount: int) -> str:
    """For ticket prices, which are known to the đồng."""
    return f"{amount:,}".replace(",", ".") + "đ"


def signed(amount: float) -> str:
    return ("+" if amount >= 0 else "−") + money(abs(amount))


def _names(dishes: Iterable[Dish]) -> str:
    return ", ".join(dish.name for dish in dishes)


def gap_text(evaluation: Evaluation, gap: DataGap) -> str:
    menu = evaluation.menu
    return GAPS[gap].format(
        unverified=len(menu.dishes(Eligibility.UNVERIFIED)),
        unanswered=len(menu.dishes(Eligibility.UNANSWERED)),
    )


def notes(evaluation: Evaluation) -> list[str]:
    result = [VALUE_NOTE]
    if not evaluation.assumptions.precooked and any(
        _cheaper_precooked(item.dish) for item in evaluation.items
    ):
        result.append(LIVE_NOTE)
    if evaluation.assumptions.precooked and not any(
        status.dish.precooked_price for status in evaluation.menu.statuses
    ):
        result.append("Không món nào có giá hàng hấp sẵn nên giả định đó không có tác dụng.")
    if evaluation.profile.capacity_g % evaluation.curve.step_g:
        result.append(f"Sức ăn được làm tròn xuống bội số của {evaluation.curve.step_g} g để tính.")
    if evaluation.near_threshold:
        result.append("Sát ngưỡng: thay đổi nhỏ về giá hoặc khẩu phần có thể làm đổi kết luận.")
    if evaluation.uncounted:
        result.append(
            f"Chưa tính {len(evaluation.uncounted)} món vì thiếu thông tin; "
            "giá trị thật có thể khác."
        )
    if evaluation.vegetable_floor_missed:
        result.append("Không đủ rau để đạt mức tối thiểu của cách ăn này.")
    if evaluation.profile.allergens:
        result.append(ALLERGY_REMINDER)
    return result


def _cheaper_precooked(dish: Dish) -> bool:
    """The two prices are entered apart, so the precooked one is not always the lower one."""
    return (
        dish.price is not None
        and dish.precooked_price is not None
        and dish.precooked_price.price_per_kg < dish.price.price_per_kg
    )


def _shared_notes(named: dict[str, Evaluation]) -> list[str]:
    """Notes of several evaluations: once when all have it, otherwise with the name in front."""
    found = {name: notes(evaluation) for name, evaluation in named.items()}
    lines = []
    for name, own in found.items():
        for note in own:
            line = note if all(note in other for other in found.values()) else f"{name}: {note}"
            if line not in lines:
                lines.append(line)
    return lines


def _notes_block(restaurant: Restaurant, lines: list[str]) -> str:
    sample = [SAMPLE_NOTE] if restaurant.is_sample else []
    return "LƯU Ý\n" + "\n".join(f"  {line}" for line in sample + lines)


def status_text(status: DishStatus) -> str:
    assert status.reason is not None  # only asked for dishes that are left out
    allergens = ", ".join(ALLERGENS[group] for group in status.allergens)
    return {
        ExclusionReason.AVOIDED: "bạn chọn không ăn",
        ExclusionReason.CONTAINS_ALLERGEN: f"có {allergens}",
        ExclusionReason.CLASSIFICATION_UNCONFIRMED: "phân loại chưa được xác nhận",
        ExclusionReason.MISSING_VALUE: "chưa có giá hoặc khối lượng",
        ExclusionReason.ALLERGEN_UNVERIFIED: f"chưa hỏi nhà hàng về {allergens}",
        ExclusionReason.ALLERGEN_UNANSWERED: f"nhà hàng không trả lời được về {allergens}",
    }[status.reason]


def question_text(question: Question, evaluation: Evaluation) -> str:
    # Only what is still unknown about these dishes: an answered allergen is not asked again.
    asked = {dish.id for dish in question.dishes}
    pending = {g for s in evaluation.menu.not_usable if s.dish.id in asked for g in s.allergens}
    allergens = ", ".join(ALLERGENS[g] for g in sorted(pending))
    names = _names(question.dishes)
    text = {
        QuestionTopic.ALLERGENS: f"{names} có dùng hoặc chế biến chung với {allergens} không?",
        QuestionTopic.REMAINING_ALLERGENS: f"Có danh sách thành phần cho {len(question.dishes)} "
        f"món còn lại chưa xác minh {allergens} không?",
        QuestionTopic.PRECOOKED: f"{names} là hàng sống hay hàng hấp sẵn?",
        QuestionTopic.PORTION_LIMIT: "Có giới hạn số phần mỗi món cho một khách không?",
        QuestionTopic.PORTION_WEIGHT: f"Một phần {names} khoảng bao nhiêu gram?",
        QuestionTopic.PRICE_INCLUDES: "Giá vé đã gồm thuế, phí phục vụ và nước uống chưa?",
    }[question.topic]
    if question.verdict_if_so is None:
        return text
    condition = {
        QuestionTopic.PRECOOKED: "là hàng hấp sẵn",
        QuestionTopic.PORTION_LIMIT: "mỗi món chỉ được một phần",
    }[question.topic]
    return f"{text} Nếu {condition}, {_new_verdict_text(question.verdict_if_so)}."


def _new_verdict_text(verdict: Verdict) -> str:
    if verdict is Verdict.INSUFFICIENT_DATA:
        return "dữ liệu hiện có không còn đủ để kết luận"
    return f"kết luận đổi thành “{VERDICTS[verdict]}”"


# -- JSON --------------------------------------------------------------------------------------


def evaluation_json(evaluation: Evaluation) -> dict[str, Any]:
    change = evaluation.sensitivity
    return {
        "style": evaluation.style,
        "verdict": evaluation.verdict,
        "verdict_label": VERDICTS[evaluation.verdict],
        "gaps": [{"code": gap, "message": gap_text(evaluation, gap)} for gap in evaluation.gaps],
        # True: the numbers below only cover the dishes with enough data, so they prove nothing.
        "provisional": not evaluation.is_conclusive,
        "near_threshold": evaluation.near_threshold,
        "capacity_g": evaluation.profile.capacity_g,
        "payable_price": evaluation.price,
        "reference_value": _range_json(evaluation),
        "margin": _margin_json(evaluation),
        "break_even_g": _grams_json(evaluation.break_even),
        "first_break_even_g": _grams_json(evaluation.first_break_even),
        "sensitivity": {
            "down_percent": None if change.down_percent is None else round(change.down_percent, 1),
            "verdict_after_down": change.down_to,
            "up_percent": None if change.up_percent is None else round(change.up_percent, 1),
            "verdict_after_up": change.up_to,
        }
        if evaluation.is_conclusive
        else None,
        "menu": [
            {
                "dish_id": item.dish.id,
                "dish_name": item.dish.name,
                "portions": item.portions,
                "edible_g": item.edible_g,
                "reference_value": round(item.value),
                "price_source": _source_json(item.dish, evaluation.assumptions.precooked),
                "portion_basis": item.dish.portion_provenance,
            }
            for item in evaluation.items
        ],
        "not_usable": [
            {
                "dish_id": status.dish.id,
                "dish_name": status.dish.name,
                "reason": status.reason,
                "message": status_text(status),
            }
            for status in evaluation.menu.not_usable
        ],
        "notes": notes(evaluation),
    }


def _margin_json(evaluation: Evaluation) -> int | None:
    return round(evaluation.margin) if evaluation.has_usable_dishes else None


def _range_json(evaluation: Evaluation) -> dict[str, int] | None:
    value = evaluation.value
    if not evaluation.has_usable_dishes:
        return None
    return {"low": round(value.low), "base": round(value.base), "high": round(value.high)}


def _grams_json(even: BreakEven) -> dict[str, int | None]:
    return {"low": even.low, "base": even.base, "high": even.high}


def _other_style_json(other: Evaluation) -> dict[str, Any]:
    """Enough to compare and to switch. The numbers are null until there is a verdict."""
    known = other.is_conclusive
    return {
        "style": other.style,
        "verdict": other.verdict,
        "verdict_label": VERDICTS[other.verdict],
        "reference_value": _range_json(other) if known else None,
        "margin": _margin_json(other) if known else None,
        "break_even_g": _grams_json(other.break_even) if known else None,
    }


def _price_used(dish: Dish, precooked: bool) -> PriceReference:
    price = dish.precooked_price if precooked and dish.precooked_price else dish.price
    assert price is not None  # a dish without a price is never on a suggested menu
    return price


def _source_json(dish: Dish, precooked: bool) -> dict[str, Any]:
    price = _price_used(dish, precooked)
    return {
        "provenance": price.provenance,
        "label": price.source_label,
        "url": price.source_url,
        "observed_on": None if price.observed_on is None else price.observed_on.isoformat(),
        "confidence": price.confidence,
    }


def _restaurant_json(restaurant: Restaurant) -> dict[str, Any]:
    return {"id": restaurant.id, "name": restaurant.name, "is_sample": restaurant.is_sample}


def _tier_json(tier: TicketTier) -> dict[str, Any]:
    return {"id": tier.id, "name": tier.name, "list_price": tier.list_price}


def evaluations_json(
    restaurant: Restaurant, tier: TicketTier, evaluations: Iterable[Evaluation]
) -> dict[str, Any]:
    return {
        "restaurant": _restaurant_json(restaurant),
        "tier": _tier_json(tier),
        "evaluations": [evaluation_json(evaluation) for evaluation in evaluations],
    }


def advice_json(advice: Advice) -> dict[str, Any]:
    return {
        "restaurant": _restaurant_json(advice.restaurant),
        "tier": _tier_json(advice.tier),
        "evaluation": evaluation_json(advice.evaluation),
        # Max Value comes first unless it is the chosen style (D-49).
        "other_styles": [_other_style_json(other) for other in advice.other_styles],
        # Most decisive first. Show the first one and fold the rest (D-51).
        "questions": [
            {
                "topic": question.topic,
                "priority": question.priority,
                "dish_ids": [dish.id for dish in question.dishes],
                "text": question_text(question, advice.evaluation),
            }
            for question in advice.questions
        ],
        "not_chosen": [
            {
                "dish_id": entry.dish.id,
                "dish_name": entry.dish.name,
                "value_change_if_included": None
                if entry.value_change is None
                else round(entry.value_change),
            }
            for entry in advice.not_chosen
        ],
    }


def comparison_json(
    comparison: Comparison, restaurant: Restaurant, reference: Comparison | None = None
) -> dict[str, Any]:
    """`reference` is the same comparison in Max Value, unless that is the chosen style (D-49)."""
    return {
        "restaurant": _restaurant_json(restaurant),
        "outcome": comparison.outcome,
        "first": evaluation_json(comparison.first),
        "second": evaluation_json(comparison.second),
        "reference": None
        if reference is None
        else {
            "outcome": reference.outcome,
            "first": _other_style_json(reference.first),
            "second": _other_style_json(reference.second),
        },
    }


def what_if_json(
    result: WhatIf, restaurant: Restaurant, reference: WhatIf | None = None
) -> dict[str, Any]:
    return {
        "restaurant": _restaurant_json(restaurant),
        "before": evaluation_json(result.before),
        "after": evaluation_json(result.after),
        "reference": None
        if reference is None
        else {
            "before": _other_style_json(reference.before),
            "after": _other_style_json(reference.after),
        },
    }


# -- Text --------------------------------------------------------------------------------------


def _break_even_text(even: BreakEven) -> str:
    if even.base is None:
        return "không đạt trong mức ăn được xét"
    return f"từ {even.base} g trở lên"


def _drops_again(evaluation: Evaluation) -> bool:
    """The price is reached now, but not at every larger amount."""
    stable = evaluation.break_even.base
    return evaluation.margin >= 0 and (stable is None or evaluation.profile.capacity_g < stable)


def evaluation_text(evaluation: Evaluation) -> str:
    value = evaluation.value
    lines = [
        f"KẾT LUẬN: {VERDICTS[evaluation.verdict]}",
        f"  Cách ăn: {STYLES[evaluation.style]}, sức ăn {evaluation.profile.capacity_g} g",
    ]
    lines += [f"  - {gap_text(evaluation, gap)}" for gap in evaluation.gaps]
    if not evaluation.has_usable_dishes:
        lines.append(f"  Giá vé phải trả: {exact_money(evaluation.price)}")
        lines.append("  Giá trị tham chiếu: chưa có món nào dùng được để tính")
        if evaluation.is_conclusive:
            lines.append(
                "  Vì sao vẫn kết luận được: "
                + (
                    "đã thử thêm từng món và tất cả các món chưa rõ về dị ứng, "
                    "giá trị vẫn không tới giá vé"
                    if evaluation.uncounted
                    else "mọi món của vé này đều bị loại với hồ sơ của bạn"
                )
            )
        return "\n".join(lines)
    provisional = "" if evaluation.is_conclusive else " (tạm tính trên món đủ thông tin)"
    lines += [
        f"  Giá vé phải trả: {exact_money(evaluation.price)}",
        f"  Giá trị tham chiếu{provisional}: {money(value.base)}, "
        f"từ {money(value.low)} đến {money(value.high)}",
        f"  Chênh lệch: {signed(evaluation.margin)}",
        f"  Điểm hòa vốn ổn định: {_break_even_text(evaluation.break_even)}",
    ]
    if _drops_again(evaluation):
        lines.append(
            f"  Ở {evaluation.profile.capacity_g} g giá trị đạt giá vé, "
            "nhưng ăn nhiều hơn có lúc lại chưa đạt"
        )
    if evaluation.items:
        lines.append(f"\nGỢI Ý THỰC ĐƠN ({evaluation.edible_g} g)")
        lines += [
            f"  {item.portions} phần {item.dish.name}: {item.edible_g} g, {money(item.value)}"
            f" [{_source_text(item.dish, evaluation.assumptions.precooked)}]"
            for item in evaluation.items
        ]
    return "\n".join(lines)


def _analysis_text(evaluation: Evaluation) -> str | None:
    """The second layer: how fragile the answer is."""
    if not evaluation.is_conclusive or not evaluation.has_usable_dishes:
        return None
    lines = []
    first, stable = evaluation.first_break_even.base, evaluation.break_even.base
    if first is not None:
        line = f"  Điểm hòa vốn đầu tiên: {first} g"
        if stable is None:
            line += "; ăn nhiều hơn có lúc giá trị lại xuống dưới giá vé, chưa có điểm ổn định"
        elif stable != first:
            line += f"; ăn nhiều hơn có lúc giá trị lại xuống dưới giá vé, ổn định từ {stable} g"
        else:
            line += ", cũng là điểm ổn định"
        lines.append(line)
    change = evaluation.sensitivity
    for word, size, verdict in (
        ("giảm", change.down_percent, change.down_to),
        ("tăng", change.up_percent, change.up_to),
    ):
        if verdict is None:
            continue
        if size is not None:
            tiny = abs(size) < 0.05
            amount = "dù chỉ một chút" if tiny else f"{abs(size):.1f}%".replace(".", ",")
            lines.append(f"  Mọi giá nguyên liệu {word} {amount} thì {_new_verdict_text(verdict)}")
        else:
            lines.append(
                f"  Nếu mọi giá nguyên liệu {word}, có thể sớm không còn đủ dữ liệu để kết luận, "
                "vì còn món chưa rõ về dị ứng"
            )
    return "\n".join(["PHÂN TÍCH CHUYÊN SÂU", *lines]) if lines else None


def _style_text(other: Evaluation) -> str:
    text = f"  {STYLES[other.style]}: {VERDICTS[other.verdict]}"
    if not other.is_conclusive or not other.has_usable_dishes:
        return text
    return (
        f"{text}, giá trị {money(other.value.base)} "
        f"(từ {money(other.value.low)} đến {money(other.value.high)}), "
        f"chênh lệch {signed(other.margin)}, "
        f"điểm hòa vốn ổn định {_break_even_text(other.break_even)}"
        + (" (hiện đạt, nhưng ăn nhiều hơn có lúc lại chưa đạt)" if _drops_again(other) else "")
    )


def _value_text(evaluation: Evaluation) -> str:
    """A total only next to a verdict: a partial total would look like the whole answer."""
    if not evaluation.is_conclusive:
        return " ".join(gap_text(evaluation, gap) for gap in evaluation.gaps)
    if not evaluation.has_usable_dishes:
        return "chưa có món nào dùng được để tính"
    return f"giá trị {money(evaluation.value.base)}, chênh lệch {signed(evaluation.margin)}"


def _source_text(dish: Dish, precooked: bool) -> str:
    price = _price_used(dish, precooked)
    if price.provenance is Provenance.SOURCED:
        return f"giá: {price.source_label}; tin cậy {CONFIDENCES[price.confidence]}"
    return "giá do bạn nhập" if price.provenance is Provenance.USER else "giá giả định"


def _not_chosen_text(entry: NotChosen) -> str:
    if entry.value_change is None:
        return (
            f"  {entry.dish.name}: một phần không vừa sức ăn, giới hạn nhóm hoặc mức rau tối thiểu"
        )
    if abs(entry.value_change) < 500:
        return f"  {entry.dish.name}: thêm vào thì giá trị gần như không đổi"
    return f"  {entry.dish.name}: nếu bắt buộc có, giá trị {signed(entry.value_change)}"


def advice_text(advice: Advice, *, explain: bool = False) -> str:
    """The answer, one reference, one question and every caution. The rest needs `explain`."""
    evaluation = advice.evaluation
    # Stars only act on Personalized, so a diner who gave some must see that style.
    all_styles = explain or bool(evaluation.profile.stars)
    others = advice.other_styles if all_styles else advice.other_styles[:1]
    questions = advice.questions if explain else advice.questions[:1]
    blocks = [
        f"{advice.restaurant.name}, vé {advice.tier.name}",
        evaluation_text(evaluation),
        "ĐỐI CHIẾU CÁCH ĂN KHÁC\n" + "\n".join(map(_style_text, others)),
    ]
    if questions:
        lines = [f"  [{PRIORITIES[q.priority]}] {question_text(q, evaluation)}" for q in questions]
        if hidden := len(advice.questions) - len(questions):
            lines.append(f"  Còn {hidden} câu khác, xem bằng --explain")
        blocks.append("NÊN HỎI NHÀ HÀNG\n" + "\n".join(lines))
    if explain and (analysis := _analysis_text(evaluation)):
        blocks.append(analysis)
    if explain and advice.not_chosen:
        blocks.append(
            "VÌ SAO KHÔNG CHỌN\n" + "\n".join(_not_chosen_text(e) for e in advice.not_chosen)
        )
    if explain and evaluation.menu.not_usable:
        blocks.append(
            "MÓN KHÔNG DÙNG ĐỂ TÍNH\n"
            + "\n".join(f"  {s.dish.name}: {status_text(s)}" for s in evaluation.menu.not_usable)
        )
    blocks.append(_notes_block(advice.restaurant, notes(evaluation)))
    return "\n\n".join(blocks)


def comparison_text(
    comparison: Comparison,
    restaurant: Restaurant,
    first_name: str,
    second_name: str,
    reference: Comparison | None = None,
) -> str:
    headlines = {
        ComparisonOutcome.FIRST: f"{first_name} hợp lý hơn với hồ sơ này",
        ComparisonOutcome.SECOND: f"{second_name} hợp lý hơn với hồ sơ này",
        ComparisonOutcome.NEITHER: "Cả hai hạng đều không đáng với hồ sơ này",
        ComparisonOutcome.INSUFFICIENT_DATA: "Chưa đủ dữ liệu để so sánh",
    }
    named = {first_name: comparison.first, second_name: comparison.second}
    rows = [
        f"  {name}: {VERDICTS[e.verdict]}, giá {exact_money(e.price)}, {_value_text(e)}"
        for name, e in named.items()
    ]
    rows.append(f"  Tính theo cách ăn “{STYLES[comparison.first.style]}”.")
    if reference is not None:
        rows.append(
            f"  Đối chiếu “{STYLES[reference.first.style]}”: {headlines[reference.outcome]}"
        )
    table = "\n".join([f"SO SÁNH: {headlines[comparison.outcome]}", *rows])
    return f"{table}\n\n{_notes_block(restaurant, _shared_notes(named))}"


def what_if_text(result: WhatIf, restaurant: Restaurant, reference: WhatIf | None = None) -> str:
    named = {"Hiện tại": result.before, "Nếu đổi": result.after}
    rows = [
        f"  {label}: {VERDICTS[e.verdict]}, {STYLES[e.style]}, {e.profile.capacity_g} g, "
        f"giá {exact_money(e.price)}, {_value_text(e)}"
        for label, e in named.items()
    ]
    if reference is not None:
        before, after = reference.before, reference.after
        rows.append(
            f"  Đối chiếu “{STYLES[after.style]}”: hiện tại {VERDICTS[before.verdict]}, "
            f"nếu đổi {VERDICTS[after.verdict]}"
        )
    table = "\n".join(["THỬ THAY ĐỔI", *rows])
    return f"{table}\n\n{_notes_block(restaurant, _shared_notes(named))}"
