"""Checks the diary of real meals and measures the app against it, once there is enough of it.

    python -m accuracy.field check   [--folder PATH]
    python -m accuracy.field metrics [--folder PATH]

How to fill the two files: docs/accuracy/FIELD_PROTOCOL.md. The minimum sizes below come from there;
they are proposals by an AI that the owner has not approved. A blank cell means unknown, never 0.
Messages give the line and the column but not the content, which may be personal.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from functools import cache
from pathlib import Path
from statistics import median

from accuracy.input_data import demo_dishes
from accuracy.observations import Problem, Row
from smart_buffet.shared.models import Dish, name_key

TEMPLATES = Path(__file__).resolve().parents[2] / "docs/accuracy/field"
PRIVATE = TEMPLATES / "private"  # in .gitignore
MEALS, DISHES = "bua_an.csv", "mon_an.csv"

MIN_WEIGHINGS = 3  # per dish
MIN_RESTAURANTS = 5
MIN_RANGE_MEALS = 10
MIN_VERDICT_MEALS, MIN_DINERS = 20, 3

SETS = {"kiem": "BỮA KIỂM", "chinh": "BỮA CHỈNH THAM SỐ (không phải kết quả kiểm)"}
FAVOURABLE = {"dang", "nghieng_dang"}
UNFAVOURABLE = {"khong", "nghieng_khong"}


@dataclass(frozen=True)
class Column:
    accepts: Callable[[str], bool]
    expected: str
    required: bool = False


def _code(letter: str) -> Column:
    pattern = re.compile(rf"{letter}[0-9]{{1,3}}")
    return Column(lambda text: bool(pattern.fullmatch(text)), f"mã như {letter}1", required=True)


def _choice(*values: str, required: bool = False) -> Column:
    return Column(values.__contains__, "một trong: " + ", ".join(values), required)


def _money(lowest: int = 1000) -> Column:
    def accepts(text: str) -> bool:
        return bool(re.fullmatch(r"[0-9]{1,9}", text)) and int(text) >= lowest

    return Column(accepts, f"số đồng đầy đủ, từ {lowest}, không có dấu chấm hay phẩy (499000)")


def _amount(lowest: float, highest: float) -> Column:
    def accepts(text: str) -> bool:
        # Three decimals are refused: "1.290" could mean two amounts.
        plain = re.fullmatch(r"[0-9]+(\.[0-9]{1,2})?", text)
        return bool(plain) and lowest <= float(text) <= highest

    return Column(accepts, f"số từ {lowest:g} đến {highest:g}, phần lẻ dùng dấu chấm (12.5)")


def _is_past_month(text: str) -> bool:
    # Digits only: a spreadsheet turns "2026-12" into a date of its own.
    known = re.fullmatch(r"20[0-9]{2}(0[1-9]|1[0-2])", text)
    return bool(known) and text <= f"{date.today():%Y%m}"


YES_NO = _choice("co", "khong")
ONE_TO_FIVE = _choice("1", "2", "3", "4", "5")
COUNTED = _choice("dem", "uoc_luong")
WEIGHED = _choice("can", "uoc_luong")
BASIS = _choice("truoc_nau", "sau_nau")

MEAL_COLUMNS = {
    "ma_bua": _code("B"),
    "ma_quan": _code("Q"),
    "nguoi_an": _code("N"),
    "tap": _choice(*SETS, required=True),
    "thang": Column(_is_past_month, "năm và tháng viết liền, không ở tương lai (202612)"),
    "gia_ve_tra": _money(),
    "doan_truoc": _choice("dang", "khong"),
    "ket_luan_app": _choice("dang", "nghieng_dang", "nghieng_khong", "khong", "chua_du"),
    "app_thap": _money(0),
    "app_uoc_tinh": _money(0),
    "app_cao": _money(0),
    "ghi_truoc_khi_an": YES_NO,
    "da_xem_ket_luan": YES_NO,
    "ghi_du_mon": YES_NO,
    "do_no": ONE_TO_FIVE,
    "dang_tien": ONE_TO_FIVE,
    "ghi_chu": Column(lambda text: len(text) <= 300, "tối đa 300 ký tự"),
}
DISH_COLUMNS = {
    "ma_bua": _code("B"),
    "mon": Column(lambda text: len(text) <= 100, "tối đa 100 ký tự", required=True),
    "dang_hang": _choice("song", "uop_da", "hap_san", "khong_ro"),
    "so_phan": _amount(0.1, 100),
    "so_phan_cach": COUNTED,
    "so_con": _amount(0.1, 1000),
    "so_con_cach": COUNTED,
    "khoi_luong_g": _amount(1, 10_000),
    "khoi_luong_cach": WEIGHED,
    "can_luc": BASIS,
    "bo_di_g": _amount(0, 10_000),
    "bo_di_cach": WEIGHED,
    "bo_di_can_luc": BASIS,
    "an_het": YES_NO,
    "gia_moi_kg": _money(),
}
QUANTITIES = {
    "so_phan": "so_phan_cach",
    "so_con": "so_con_cach",
    "khoi_luong_g": "khoi_luong_cach",
    "bo_di_g": "bo_di_cach",
}

# Compared without accents. They catch slips, not every way to describe a person.
HEALTH = re.compile(
    r"di[ _-]?ung|allerg|benh|suc[ _-]?khoe|health|tieu[ _-]?duong|huyet[ _-]?ap|mang[ _-]?thai"
)
CONTACT = {
    "email": re.compile(r"\S@\S"),
    "số điện thoại hoặc số giấy tờ": re.compile(r"(?<![0-9.])(\+?84|0)([ .-]?[0-9]){8,11}"),
    "địa chỉ web": re.compile(r"https?://|www\.|facebook|zalo"),
}


def _plain(text: str) -> str:
    letters = unicodedata.normalize("NFD", text.casefold().replace("đ", "d"))
    return "".join(letter for letter in letters if not unicodedata.combining(letter))


def _personal(text: str) -> str | None:
    """What kind of personal data a cell seems to hold. Never the data itself."""
    plain = _plain(text)
    if HEALTH.search(plain):
        return "thông tin dị ứng hoặc sức khỏe"
    return next((kind for kind, pattern in CONTACT.items() if pattern.search(plain)), None)


def _cell_problems(row: Row, columns: Mapping[str, Column]) -> list[str]:
    wrong = []
    for name, column in columns.items():
        if not row[name]:
            if column.required:
                wrong.append(f"{name} đang trống")
        elif kind := _personal(row[name]):
            wrong.append(f"{name} có vẻ chứa {kind}. Xóa khỏi file")
        elif not column.accepts(row[name]):
            wrong.append(f"{name} phải là {column.expected}")
    return wrong


def _meal_problems(row: Row) -> list[str]:
    wrong = _cell_problems(row, MEAL_COLUMNS)
    values = [int(row[name]) for name in ("app_thap", "app_uoc_tinh", "app_cao") if row[name]]
    if not wrong and values != sorted(values):
        wrong.append("cần app_thap <= app_uoc_tinh <= app_cao")
    return wrong


def _dish_problems(row: Row) -> list[str]:
    wrong = _cell_problems(row, DISH_COLUMNS)
    for quantity, method in QUANTITIES.items():
        if bool(row[quantity]) != bool(row[method]):
            wrong.append(f"{quantity} và {method} phải cùng điền hoặc cùng để trống")
    if row["dang_hang"] == "hap_san" and row["can_luc"] == "truoc_nau":
        wrong.append("hàng hap_san không thể cân truoc_nau")
    if not wrong and _same_basis(row) and float(row["bo_di_g"]) >= float(row["khoi_luong_g"]):
        wrong.append("bo_di_g phải nhỏ hơn khoi_luong_g")
    return wrong


def _header_problem(header: Sequence[str], columns: Iterable[str]) -> str | None:
    if header == list(columns):
        return None
    extra = [name for name in header if name not in columns]
    if any(map(_personal, extra)):
        return "có cột về dị ứng, sức khỏe hoặc liên lạc. Xóa cả cột: file này không thu loại đó"
    missing = [name for name in columns if name not in header]
    if extra:
        return f"có {len(extra)} cột lạ. Chỉ dùng đúng các cột của file mẫu"
    return f"thiếu cột: {', '.join(missing)}" if missing else "cột bị lặp hoặc sai thứ tự file mẫu"


def _read(
    path: Path, columns: Mapping[str, Column], check: Callable[[Row], list[str]]
) -> tuple[list[tuple[int, Row]], list[Problem]]:
    """The rows without an error of their own, with their line, and everything that is wrong."""

    def failed(message: str, line: int = 0) -> tuple[list[tuple[int, Row]], list[Problem]]:
        return [], [Problem(path.name, line, message)]

    if not path.is_file():
        return failed("chưa có file. Chép file mẫu cùng tên trong docs/accuracy/field/ sang đây")
    try:
        text = path.read_text(encoding="utf-8-sig")
        # Spreadsheets set to Vietnamese save with semicolons.
        delimiter = ";" if ";" in text.partition("\n")[0] else ","
        reader = csv.reader(text.splitlines(keepends=True), delimiter=delimiter, strict=True)
        lines = [(reader.line_num, [cell.strip() for cell in cells]) for cells in reader]
    except (UnicodeDecodeError, csv.Error):
        return failed("không đọc được. Lưu lại bằng loại 'CSV UTF-8'")
    lines = [(line, cells) for line, cells in lines if any(cells)]
    if not lines:
        return failed("file rỗng, chưa có dòng tiêu đề")
    if message := _header_problem(lines[0][1], columns):
        return failed(message, lines[0][0])

    good: list[tuple[int, Row]] = []
    problems = []
    for line, cells in lines[1:]:
        if len(cells) != len(columns):
            problems.append(Problem(path.name, line, f"có {len(cells)} ô, cần {len(columns)}"))
            continue
        row = dict(zip(columns, cells, strict=True))
        wrong = check(row)
        problems += [Problem(path.name, line, message) for message in wrong]
        if not wrong:
            good.append((line, row))
    if len(lines) == 1:
        problems.append(Problem(path.name, 1, "chưa có dòng nào", is_error=False))
    return good, problems


@dataclass(frozen=True)
class Diary:
    meals: Mapping[str, Row]
    dishes: tuple[Row, ...]
    problems: tuple[Problem, ...]

    @property
    def errors(self) -> int:
        return sum(problem.is_error for problem in self.problems)


def read(folder: Path = PRIVATE) -> Diary:
    meal_rows, problems = _read(folder / MEALS, MEAL_COLUMNS, _meal_problems)
    dish_rows, dish_problems = _read(folder / DISHES, DISH_COLUMNS, _dish_problems)
    problems += dish_problems
    meals: dict[str, Row] = {}
    for line, row in meal_rows:
        if row["ma_bua"] in meals:
            problems.append(Problem(MEALS, line, "ma_bua bị trùng"))
        meals[row["ma_bua"]] = row
    if any(row["ghi_chu"] for row in meals.values()):
        message = "có ghi_chu: tự đọc lại, không để tên người hay tên quán. Máy không nhận ra tên"
        problems.append(Problem(MEALS, 0, message, is_error=False))
    first_line: dict[tuple[str, ...], int] = {}
    for line, row in dish_rows:
        same = first_line.setdefault(tuple(row.values()), line)
        if same != line and row["khoi_luong_cach"] == "can":
            message = f"giống hệt dòng {same}. Mỗi lần cân là một dòng; chép trùng thì xóa"
            problems.append(Problem(DISHES, line, message, is_error=False))
        if row["ma_bua"] not in meals:
            message = f"ma_bua không có trong {MEALS}, hoặc dòng của bữa đó đang lỗi"
            problems.append(Problem(DISHES, line, message))
        if _known_dish(row) is None:
            message = (
                "mon không có trong dữ liệu mẫu nên không so được khối lượng một phần. "
                "Đọc lại: chỉ ghi tên món, không để tên người hay tên quán"
            )
            problems.append(Problem(DISHES, line, message, is_error=False))
        if row["khoi_luong_cach"] == "can" and not row["can_luc"]:
            message = "đã cân nhưng chưa ghi can_luc nên số cân không được dùng"
            problems.append(Problem(DISHES, line, message, is_error=False))
    return Diary(meals, tuple(row for _, row in dish_rows), tuple(problems))


@cache
def _catalogue() -> dict[str, Dish]:
    """The sample dishes by code and by name."""
    dishes = demo_dishes()
    return {name_key(d.name): d for d in dishes} | {d.id: d for d in dishes}


def _known_dish(row: Row) -> Dish | None:
    return _catalogue().get(name_key(row["mon"]))


def _same_basis(row: Row) -> bool:
    """Served and waste both weighed, both before or both after cooking."""
    weighed = row["khoi_luong_cach"] == row["bo_di_cach"] == "can"
    return weighed and row["can_luc"] == row["bo_di_can_luc"] != ""


@dataclass(frozen=True)
class Finding:
    """One figure, or what is missing before there can be one."""

    label: str
    text: str = ""
    missing: tuple[str, ...] = ()

    def __str__(self) -> str:
        if self.missing:
            return f"{self.label}: NOT MEASURABLE, cần thêm {'; '.join(self.missing)}"
        return f"{self.label}: {self.text}"


def _short(*needs: tuple[int, int, str]) -> tuple[str, ...]:
    """What is missing, from (how many there are, how many are needed, of what)."""
    return tuple(
        f"{need - have} {what} (có {have}/{need})" for have, need, what in needs if have < need
    )


def _against(app: float, seen: float, unit: str = "") -> str:
    return f"đo {seen:.3g}{unit}, app {app:.3g}{unit}, app lệch {app / seen - 1:+.0%}"


def portion_findings(meals: Mapping[str, Row], dishes: Iterable[Row]) -> list[Finding]:
    """Grams per portion as bought, each restaurant first, so a much visited one counts once."""
    found: dict[str, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    for row in dishes:
        dish = _known_dish(row)
        weighed = row["khoi_luong_cach"] == "can" and row["can_luc"] == "truoc_nau"
        if dish and dish.portion_g and weighed and row["so_phan_cach"] == "dem":
            one = float(row["khoi_luong_g"]) / float(row["so_phan"])
            found[dish.id][meals[row["ma_bua"]]["ma_quan"]].append(one)

    title, findings = "Khối lượng một phần", []
    for dish_id, restaurants in sorted(found.items()):
        app = _catalogue()[dish_id].portion_g
        assert app is not None, "only dishes with a portion were collected"
        enough = []
        for restaurant, grams in sorted(restaurants.items()):
            label = f"{title}, {dish_id}, quán {restaurant}"
            if missing := _short((len(grams), MIN_WEIGHINGS, "lần cân")):
                findings.append(Finding(label, missing=missing))
            else:
                enough.append(median(grams))
                text = f"{_against(app, enough[-1], ' g')} ({len(grams)} lần cân)"
                findings.append(Finding(label, text))
        label = f"{title}, {dish_id}, nhiều quán"
        what = f"quán đủ {MIN_WEIGHINGS} lần cân"
        if missing := _short((len(enough), MIN_RESTAURANTS, what)):
            findings.append(Finding(label, missing=missing))
        else:
            text = f"{_against(app, median(enough), ' g')} ({len(enough)} quán)"
            findings.append(Finding(label, text))
    needed = f"{MIN_WEIGHINGS} lần cân truoc_nau, có đếm số phần, cho một món mẫu"
    return findings or [Finding(title, missing=(needed,))]


def edible_findings(dishes: Iterable[Row]) -> list[Finding]:
    """1 - waste / served. Only the share weighed before cooking compares with the app's."""
    found: dict[tuple[str, str, str], list[float]] = defaultdict(list)
    for row in dishes:
        dish, form = _known_dish(row), row["dang_hang"]
        # Food left on the plate would pass for shell.
        if dish and _same_basis(row) and row["an_het"] == "co" and form not in ("", "khong_ro"):
            share = 1 - float(row["bo_di_g"]) / float(row["khoi_luong_g"])
            found[dish.id, form, row["can_luc"]].append(share)

    title, findings = "Tỷ lệ ăn được", []
    for (dish_id, form, basis), shares in sorted(found.items()):
        label = f"{title}, {dish_id}, {form}, cân {basis}"
        if missing := _short((len(shares), MIN_WEIGHINGS, "lần cân trước và sau")):
            findings.append(Finding(label, missing=missing))
            continue
        seen = median(shares)
        if basis == "truoc_nau":
            text = _against(_catalogue()[dish_id].edible_ratio, seen)
        else:
            text = f"đo {seen:.3g}, không so với app vì app tính trên khối lượng khi mua"
        findings.append(Finding(label, f"{text} ({len(shares)} lần cân)"))
    needed = f"{MIN_WEIGHINGS} lần cân cả món và phần bỏ đi, cùng dang_hang và cùng lúc, ăn hết"
    return findings or [Finding(title, missing=(needed,))]


def true_value(rows: Sequence[Row]) -> float | None:
    """Weighed grams as bought times the price per kg entered, over every dish of one meal.

    None unless every row has both and was finished. Precooked food is sold cooked, so its weight
    when served is the weight as bought.
    """
    total = 0.0
    for row in rows:
        as_bought = row["can_luc"] == "truoc_nau" or row["dang_hang"] == "hap_san"
        weighed = row["khoi_luong_cach"] == "can" and as_bought
        if not weighed or not row["gia_moi_kg"] or row["an_het"] != "co":
            return None
        total += float(row["khoi_luong_g"]) / 1000 * int(row["gia_moi_kg"])
    return total if rows else None


def range_finding(meals: Mapping[str, Row], dishes: Iterable[Row]) -> Finding:
    eaten = defaultdict(list)
    for row in dishes:
        eaten[row["ma_bua"]].append(row)
    places: Counter[str] = Counter()
    for meal_id, meal in meals.items():
        value = true_value(eaten[meal_id])
        noted = meal["ghi_truoc_khi_an"] == meal["ghi_du_mon"] == "co"
        if value is None or not noted or not meal["app_thap"] or not meal["app_cao"]:
            continue
        low, high = int(meal["app_thap"]), int(meal["app_cao"])
        places["dưới" if value < low else "trên" if value > high else "trong"] += 1
    label, n = "Khoảng dự báo chứa giá trị thật", places.total()
    if missing := _short((n, MIN_RANGE_MEALS, "bữa cân đủ mọi món, có giá và khoảng của app")):
        return Finding(label, missing=missing)
    text = f"{places['trong']}/{n} bữa; thấp hơn khoảng {places['dưới']}, cao hơn {places['trên']}"
    return Finding(label, text)


def verdict_finding(meals: Iterable[Row]) -> Finding:
    """Only meals that can agree or disagree count: the app decided, and the rating is not 3."""
    noted = [m for m in meals if m["ghi_truoc_khi_an"] == "co" and m["ket_luan_app"]]
    decided = [m for m in noted if m["ket_luan_app"] in FAVOURABLE | UNFAVOURABLE]
    rated = [m for m in decided if m["dang_tien"] not in ("", "3")]
    n, label = len(rated), "Kết luận của app so với cảm nhận"
    if missing := _short(
        (n, MIN_VERDICT_MEALS, "bữa so được"),
        (len({m["nguoi_an"] for m in rated}), MIN_DINERS, "người"),
        (len({m["ma_quan"] for m in rated}), MIN_RESTAURANTS, "quán"),
    ):
        return Finding(label, missing=missing)

    def liked(meal: Row) -> bool:
        return meal["dang_tien"] in ("4", "5")

    def agrees(meal: Row) -> bool:
        return (meal["ket_luan_app"] in FAVOURABLE) == liked(meal)

    agreed, always = sum(map(agrees, rated)), sum(map(liked, rated))
    unseen = [m for m in rated if m["da_xem_ket_luan"] == "khong"]
    favourable = [m for m in rated if m["ket_luan_app"] in FAVOURABLE]
    return Finding(
        label,
        f"khớp {agreed}/{n} ({agreed / n:.0%}); đoán 'lúc nào cũng đáng' khớp {always}/{n} "
        f"({always / n:.0%}), app {'hơn' if agreed > always else 'KHÔNG hơn'} cách đó\n"
        f"    app nói đáng mà người ăn chấm 1-2: {sum(not liked(m) for m in favourable)}"
        f"/{len(favourable)} bữa app nói đáng\n"
        f"    riêng bữa chưa xem kết luận trước khi chấm: khớp {sum(map(agrees, unseen))}"
        f"/{len(unseen)}\n"
        f"    để riêng: {sum(m['dang_tien'] == '3' for m in decided)} bữa chấm 3, "
        f"{len(noted) - len(decided)} bữa app chưa đủ dữ liệu",
    )


def findings_of(diary: Diary, chosen: str) -> list[Finding]:
    """All figures of one set of meals; the other set never enters them."""
    meals = {meal_id: meal for meal_id, meal in diary.meals.items() if meal["tap"] == chosen}
    dishes = [row for row in diary.dishes if row["ma_bua"] in meals]
    return [
        *portion_findings(meals, dishes),
        *edible_findings(dishes),
        range_finding(meals, dishes),
        verdict_finding(meals.values()),
    ]


def main(arguments: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Kiểm tra và tính số liệu từ nhật ký bữa ăn.")
    parser.add_argument("command", choices=("check", "metrics"))
    parser.add_argument("--folder", type=Path, default=PRIVATE)
    options = parser.parse_args(arguments)

    diary = read(options.folder)
    for problem in diary.problems:
        print(problem)
    if diary.errors:
        print(f"Tổng: {diary.errors} lỗi. Sửa xong mới tính được số liệu.")
        return 1
    split = Counter(meal["tap"] for meal in diary.meals.values())
    weighed = sum(row["khoi_luong_cach"] == "can" for row in diary.dishes)
    print(
        f"Hợp lệ: {len(diary.meals)} bữa ({split['kiem']} kiểm, {split['chinh']} chỉnh), "
        f"{len(diary.dishes)} dòng món, {weighed} dòng có cân."
    )
    if options.command == "metrics":
        print("Các mức tối thiểu là đề xuất của AI, chờ PO duyệt.")
        for chosen, title in SETS.items():
            print(f"\n{title}: {split[chosen]} bữa")
            for finding in findings_of(diary, chosen):
                print(f"  {finding}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
