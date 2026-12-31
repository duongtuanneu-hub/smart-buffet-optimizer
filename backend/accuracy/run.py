"""Runs every part: `cd backend && PYTHONPATH=src python -m accuracy.run [--json PATH]`.

The parts are printed one after the other and never averaged: a perfect algorithm fed with wrong
prices still gives wrong advice.
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import sys
import time
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from accuracy import algorithm, allergy, input_data, sensitivity, verdicts
from accuracy.data_files import origin
from accuracy.observations import DATA_DIR
from smart_buffet import __version__
from smart_buffet.modules.optimizer.engine.domain.policy import DEFAULT_POLICY, EnginePolicy

DEFAULT_SEED = 20
# (random menus, menus for invariants, largest menu, menus for verdicts)
QUICK, THOROUGH = (200, 60, 6, 150), (1500, 400, 7, 1000)

REAL_WORLD = {
    "status": "NOT MEASURABLE",
    "reason": "chưa có dữ liệu thực tế để đối chiếu; không dùng số thay thế",
    "missing_data": [
        "khối lượng một phần do nhà hàng phục vụ, cân thật theo từng món, nhiều lượt và nhiều quán",
        "phần ăn được sau khi bỏ vỏ và xương, cân ở món thật",
        "dạng hàng nhà hàng dùng (sống, ướp đá, hấp sẵn) và giá của đúng dạng đó",
        "số gram và số phần từng món mà người ăn thật sự ăn, kèm sức ăn họ khai trước",
        "đánh giá của người ăn sau bữa: vé có đáng tiền không, ghi độc lập với kết luận của app",
    ],
}


def policy_values(policy: EnginePolicy) -> dict[str, Any]:
    """The numbers the results depend on, so that two reports can be compared."""
    plain = {
        f.name: getattr(policy, f.name)
        for f in dataclasses.fields(policy)
        if f.name not in ("styles", "scenarios")
    }
    return {
        **{name: v if isinstance(v, int | str) else float(v) for name, v in plain.items()},
        "styles": {k.value: dataclasses.asdict(v) for k, v in policy.styles.items()},
        "scenarios": {
            k.value: {name: float(v) for name, v in dataclasses.asdict(factors).items()}
            for k, factors in policy.scenarios.items()
        },
    }


def run(seed: int, thorough: bool, folder: Path = DATA_DIR) -> dict[str, Any]:
    menus, invariants, largest, verdict_menus = THOROUGH if thorough else QUICK
    return {
        "format": 1,
        "seed": seed,
        "thorough": thorough,
        "engine_version": __version__,
        "policy": policy_values(DEFAULT_POLICY),
        "1_algorithm": algorithm.measure(seed, menus, invariants, largest),
        "2_verdicts": verdicts.measure(seed, verdict_menus),
        "3_allergy_filter": allergy.measure(thorough),
        "4_input_data": {
            "origin": origin(folder),
            "prices": input_data.measure_prices(folder),
            "edible_shares": input_data.measure_yields(folder),
        },
        "5_real_world": REAL_WORLD,
        "sensitivity": sensitivity.measure(),
    }


def _heading(text: str) -> str:
    return f"\n{text}\n{'-' * len(text)}"


def _failures(part: Mapping[str, Any]) -> list[str]:
    if not part["failures"]:
        return []
    return [f"  CÓ {part['failures']} SAI LỆCH. Ví dụ: {json.dumps(e)}" for e in part["examples"]]


CHECKS = {
    "reference_vs_hand_worked_vectors": "Bộ giải đối chiếu khớp đáp án tính tay",
    "reference_by_group_vs_all_combinations": "Vét cạn theo nhóm khớp vét cạn toàn bộ",
    "value_at_each_capacity": "Giá trị ở từng mức sức ăn",
    "menu_value": "Tổng giá trị thực đơn",
    "first_break_even": "Điểm hòa vốn đầu tiên",
    "stable_break_even": "Điểm hòa vốn ổn định",
    "only_usable_dishes": "Chỉ dùng món được phép",
    "capacity_kept": "Không vượt sức ăn",
    "group_cap_kept": "Không vượt trần nhóm",
    "max_portions_kept": "Không vượt số phần tối đa",
    "vegetable_minimum_kept_if_possible": "Đủ rau tối thiểu khi có thể",
    "vegetable_warning": "Báo đúng khi không đủ rau",
    "max_value_grows_with_capacity": "Ăn được nhiều hơn thì giá trị cao nhất không giảm",
    "dearer_ticket_is_never_better": "Vé đắt hơn không bao giờ thành đáng hơn",
    "ticket_price_leaves_value_alone": "Đổi giá vé không đổi giá trị",
    "dish_order_leaves_value_alone": "Đổi thứ tự món không đổi giá trị và kết luận",
    "dish_order_changes_menu_only_on_a_tie": "Đổi thứ tự món chỉ đổi thực đơn khi hòa",
    "quick_what_if_equals_direct": "Tính nhanh what-if khớp tính lại từ đầu",
    "what_if_equals_exhaustive_answer": "What-if khớp vét cạn",
}


def describe_algorithm(part: Mapping[str, Any]) -> list[str]:
    scope, gap, wide = part["scope"], part["optimality_gap"], part["range_widened_to_contain_base"]
    lines = [
        _heading("1. Thuật toán: so với vét cạn"),
        f"Phạm vi: {scope['random_menus']} thực đơn ngẫu nhiên, mỗi thực đơn "
        f"{scope['dishes_per_random_menu'][0]}-{scope['dishes_per_random_menu'][1]} món; "
        f"{scope['sample_menu_and_diner_pairs']} cặp thực đơn mẫu và người ăn; "
        f"{scope['invariant_menus']} thực đơn cho các tính chất.",
    ]
    lines += [
        f"  {CHECKS[name]}: {counts['failures']} sai / {counts['n']}"
        for name, counts in part["checks"].items()
    ]
    lines += [
        f"  Khoảng cách tới tối ưu: {gap['below_optimum']} thực đơn kém tối ưu / {gap['menus']}, "
        f"lớn nhất {gap['largest_share']:.2%}",
        f"  Ghi chú: ở {wide['widened']}/{wide['capacities']} mức sức ăn, kịch bản thận trọng hoặc "
        "lạc quan nằm sai phía so với kịch bản cơ sở và khoảng được nới để chứa giá trị cơ sở.",
        *_failures(part),
    ]
    return lines


def describe_verdicts(part: Mapping[str, Any]) -> list[str]:
    names = {
        "all_answers_known": "Đủ thông tin dị ứng",
        "some_answers_missing": "Thiếu thông tin dị ứng hoặc khối lượng",
        "within_1_dong": "Cách ngưỡng không quá 1đ",
        "within_5_percent": "Cách ngưỡng không quá 5%",
        "further_away": "Xa hơn",
    }
    lines = [
        _heading("2. Kết luận: so với quy tắc tự suy ra từ vét cạn"),
        f"Phạm vi: {part['scope']['menus']} thực đơn, 3 cách ăn, nhiều giá vé quanh ngưỡng. Các "
        "kết luận của cùng một thực đơn không độc lập với nhau.",
    ]
    for title in ("by_kind", "by_distance_to_threshold"):
        for name, c in part[title].items():
            lines.append(
                f"  {names[name]}: khớp {c['agree']}/{c['verdicts']}; "
                f"báo đáng nhầm {c['false_positive']}, báo không đáng nhầm {c['false_negative']}; "
                f"chưa đủ dữ liệu {c['insufficient']} (đối chiếu {c['insufficient_expected']}); "
                f"báo đáng khi lỗ {c['favourable_at_a_loss']}"
            )
    more = part["conclusive_but_a_group_of_answers_could_change_it"]
    lines.append(
        f"  Giới hạn đã biết (D-59), không phải lỗi: {more.get('could_change', 0)}/"
        f"{more.get('verdicts', 0)} kết luận dứt khoát vẫn có thể đổi nếu một nhóm món khác "
        "cùng được xác minh."
    )
    return lines + _failures(part)


def describe_allergy(part: Mapping[str, Any]) -> list[str]:
    gate, whole = part["filter"], part["whole_engine"]
    return [
        _heading("3. Lọc dị ứng: liệt kê mọi câu trả lời"),
        f"  Bộ lọc: {part['scope']['filter']}",
        f"    {gate['assignments']} trường hợp; món cấm lọt qua {gate['forbidden_dish_let_in']}; "
        f"món được phép bị chặn {gate['allowed_dish_kept_out']}",
        f"  Cả engine: {part['scope']['whole_engine']}",
        f"    {whole['assignments']} trường hợp, {whole['menus']} thực đơn; món cấm xuất hiện "
        f"{whole['forbidden_dish_served']} / {whole['dishes_that_must_stay_out']} lượt phải loại; "
        f"món được phép bị bỏ {whole['allowed_dish_left_out']}; giá trị tính lẫn món khác "
        f"{whole['value_counts_other_dishes']}",
        "  Không kiểm được: câu trả lời của nhà hàng có đúng không, và nhiễm chéo.",
        *_failures(part),
    ]


def _metric_line(name: str, m: Mapping[str, Any], unit: str, scale: float) -> str:
    size = (
        f"n = {m['n_dishes']} món, {m['n_observations']} quan sát, "
        f"{m['n_independent_sources']} nguồn độc lập"
    )
    if m["status"] != "measured":
        return f"  {name}: NOT MEASURABLE, {m['reason']} ({size})"
    return (
        f"  {name}: MAE {m['mae'] * scale:,.0f} {unit}, WAPE {m['wape']:.1%}, "
        f"lệch có dấu {m['bias']:+.1%} ({size})"
    )


def describe_input(title: str, part: Mapping[str, Any], unit: str, scale: float) -> list[str]:
    rows = part["rows"]
    lines = [
        f"  {title}",
        f"  Đọc {rows['read']} dòng, {rows['data_errors']} lỗi dữ liệu, {rows['holdout']} dòng "
        f"holdout, {rows['usable']} dòng đủ điều kiện. Loại vì ghi chú KHÔNG TÍNH hoặc SNIPPET: "
        f"{rows['excluded_by_note']} dòng."
        if part["file_present"]
        else "  Chưa có file dữ liệu.",
    ]
    lines.append(_metric_line("Chung", part["overall"], unit, scale))
    lines += [
        _metric_line(f"Nhóm {group}", m, unit, scale) for group, m in part["by_dish_group"].items()
    ]
    for name, title in (
        ("groups_without_any_holdout", "Nhóm không có quan sát holdout nào"),
        ("groups_with_holdout_but_nothing_comparable", "Nhóm có holdout nhưng không so được"),
    ):
        lines.append(f"  {title}: {', '.join(part[name]) or 'không có'}")
    c = part["coverage"]
    size = f"{c['n_dish_source_pairs']} cặp món-nguồn, {c['n_independent_sources']} nguồn"
    if c["status"] == "measured":
        lines.append(
            f"  Nằm trong khoảng hệ số {c['factors']}: {c['inside']}/{c['n_dish_source_pairs']}, "
            f"thấp hơn {c['below']}, cao hơn {c['above']} ({size})"
        )
    else:
        lines.append(f"  Độ phủ của khoảng hệ số: NOT MEASURABLE, {c['reason']} ({size})")
    lines += [
        f"    {d['id']}: dữ liệu mẫu {d['catalogue']:,.10g}, quan sát {d['observed']:,.10g}, "
        f"lệch {d['error_share']:+.0%} ({d['sources']} nguồn)"
        for d in part["dishes"]
    ]
    if part["left_out"]:
        lines.append("  Quan sát holdout không dùng:")
        lines += [f"    {reason}: {count}" for reason, count in part["left_out"].items()]
    return lines


def describe_sensitivity(part: Mapping[str, Any], shown: int = 10) -> list[str]:
    names = {"price": "giá", "portion": "khối lượng phần", "edible_share": "tỷ lệ ăn được"}
    lines = [
        _heading("Độ nhạy (KHÔNG phải độ chính xác)"),
        f"  {part['situations']} tình huống mẫu, đổi {part['changes_percent']}%.",
    ]
    for name, e in part["all_dishes_together"].items():
        lines.append(
            f"  Đổi {names[name]} của mọi món cùng lúc: kết luận đổi "
            f"{e['verdict_changes']}/{e['trials']} lần, theo mức {e['verdict_changes_by_percent']}"
            f"; đang nghiêng về đáng mà giá trị xuống dưới giá vé "
            f"{e['favourable_but_below_ticket']}/{e['favourable_trials']}"
        )
    lines.append("  Từng món, ảnh hưởng tới kết luận nhiều nhất trước:")
    for row in part["ranking"][:shown]:
        smallest = row["smallest_change_percent"]
        lines.append(
            f"    {row['dish']} ({names[row['input']]}): đổi kết luận "
            f"{row['verdict_changes']}/{row['trials']}, "
            + (f"sớm nhất ở ±{smallest}%, " if smallest else "không đổi trong khoảng thử, ")
            + f"giá trị cơ sở đổi tối đa {row['largest_value_change']:.1%}"
        )
    return lines


def describe(result: Mapping[str, Any]) -> str:
    data, real = result["4_input_data"], result["5_real_world"]
    lines = [
        "ĐO ĐỘ CHÍNH XÁC CỦA ENGINE. Năm phần riêng, không gộp thành một con số.",
        f"Seed {result['seed']}, engine {result['engine_version']}. Tham số còn tạm (D-60).",
        *describe_algorithm(result["1_algorithm"]),
        *describe_verdicts(result["2_verdicts"]),
        *describe_allergy(result["3_allergy_filter"]),
        _heading("4. Dữ liệu đầu vào: so với quan sát để riêng (holdout)"),
        f"  {data['origin']}",
        *describe_input("Giá mỗi kg", data["prices"], "đ/kg", 1),
        *describe_input("Tỷ lệ ăn được", data["edible_shares"], "điểm phần trăm", 100),
        _heading("5. Giá trị thật và lời khuyên ngoài đời"),
        f"  {real['status']}: {real['reason']}. Còn thiếu:",
        *(f"    - {item}" for item in real["missing_data"]),
        *describe_sensitivity(result["sensitivity"]),
    ]
    return "\n".join(lines)


def main(arguments: Sequence[str] | None = None) -> int:
    """1 when the engine and a reference disagree. Bad input prices do not fail the run."""
    parser = argparse.ArgumentParser(description="Đo độ chính xác của engine, từng phần riêng.")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--thorough", action="store_true", help="nhiều ca hơn, chạy lâu hơn")
    parser.add_argument("--json", type=Path, metavar="PATH", help="ghi kết quả đầy đủ")
    parser.add_argument("--data", type=Path, default=DATA_DIR, help="thư mục dữ liệu quan sát")
    options = parser.parse_args(arguments)

    started = time.perf_counter()
    result = run(options.seed, options.thorough, options.data)
    print(describe(result))
    print(f"\nThời gian chạy: {time.perf_counter() - started:.0f} giây.")
    if options.json:
        text = json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False)
        options.json.write_text(text + "\n", encoding="utf-8")
    parts = ("1_algorithm", "2_verdicts", "3_allergy_filter")
    return 1 if any(result[part]["failures"] for part in parts) else 0


if __name__ == "__main__":
    sys.exit(main())
