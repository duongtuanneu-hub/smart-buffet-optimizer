"""Reads the observed prices and yields. Files are untrusted: problems are reported, not raised."""

from __future__ import annotations

import csv
import re
from collections import defaultdict
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

from accuracy.data_files import DATA, DATA_ROOT

DATA_DIR = DATA_ROOT / DATA
PRICES_FILE, YIELDS_FILE = "price_observations.csv", "yield_observations.csv"

PRICE_COLUMNS = [
    "observation_id",
    "ingredient_id",
    "ingredient_name",
    "dish_ids",
    "form",
    "size_grade",
    "price_type",
    "city",
    "seller",
    "seller_group",
    "price_vnd",
    "quantity",
    "unit",
    "price_per_kg",
    "conversion_note",
    "source_url",
    "source_date",
    "observed_date",
    "evidence_level",
    "collection",
    "note",
]
YIELD_COLUMNS = [
    "observation_id",
    "ingredient_id",
    "ingredient_name",
    "dish_ids",
    "measure",
    "value",
    "unit",
    "basis",
    "species_in_source",
    "species_match",
    "source_name",
    "source_url",
    "observed_date",
    "collection",
    "note",
]
# An ingredient that no sample dish uses has no dish_ids.
OPTIONAL = {"dish_ids", "size_grade", "city", "conversion_note", "source_date", "note", "basis"}

COLLECTIONS = {"calibration", "holdout"}
EVIDENCE_LEVELS = {"page", "snippet"}
PRICE_TYPES = {"retail", "wholesale", "market", "restaurant"}  # docs/sprint/data dictionary
FORMS = {"live", "chilled", "frozen", "cooked", "fillet", "cut", "unspecified"}
UNITS_PER_KG = {"kg": 1.0, "g": 1000.0}
# Unit and highest plausible value of each measure; 45 and 0.45 are easy to mix up.
MEASURES = {
    "edible_ratio": ("tỷ lệ", 1.0),
    "cooking_yield": ("tỷ lệ", 3.0),
    "portion_weight_g": ("g/lát", 5000.0),
}
SPECIES_MATCHES = {"same", "same_genus", "proxy"}
# How the collector marks a row that was seen but must not enter any metric: no unit, a page that
# contradicts itself, another product, or only a search result read instead of the page.
NOT_COUNTED = ("KHÔNG TÍNH", "SNIPPET")

Row = Mapping[str, str]


@dataclass(frozen=True)
class Problem:
    """`line` is the line in the file, the header being line 1. 0 is the file as a whole."""

    file: str
    line: int
    message: str
    is_error: bool = True

    def __str__(self) -> str:
        level = "LỖI" if self.is_error else "CẢNH BÁO"
        return f"{level} {self.file}:{self.line}: {self.message}"


@dataclass(frozen=True)
class Table:
    """Rows without an error of their own. `present` is False when there is no file."""

    present: bool
    rows: tuple[Row, ...]
    read: int
    problems: tuple[Problem, ...]


def number(text: str) -> float | None:
    """A plain decimal. Thousands separators are refused: "1.290" could mean two amounts."""
    return float(text) if re.fullmatch(r"\d+(\.\d+)?", text) else None


def web_host(url: str) -> str | None:
    """The host of a complete web address, without "www."; None for anything else."""
    try:
        parts = urlsplit(url)
        host = parts.hostname or ""
    except ValueError:
        return None
    named = re.fullmatch(r"([a-z0-9-]+\.)+[a-z]{2,}", host)
    if parts.scheme not in ("http", "https") or not named or re.search(r"\s", url):
        return None
    # An address must not carry a login, and nothing here needs one.
    return None if parts.username or parts.password else host.removeprefix("www.")


def dish_ids(row: Row) -> list[str]:
    return [part.strip() for part in row["dish_ids"].split("|") if part.strip()]


def is_counted(row: Row) -> bool:
    return not any(mark in row["note"].upper() for mark in NOT_COUNTED)


def _day(text: str) -> date | None:
    try:
        return date.fromisoformat(text) if len(text) == 10 else None
    except ValueError:
        return None


def _common(row: Row, columns: Sequence[str], today: date) -> list[str]:
    wrong = [f"{name} đang trống" for name in columns if name not in OPTIONAL and not row[name]]
    if row["collection"] and row["collection"] not in COLLECTIONS:
        wrong.append(f"collection phải là một trong {sorted(COLLECTIONS)}")
    if row["source_url"] and web_host(row["source_url"]) is None:
        wrong.append("source_url không phải địa chỉ web hợp lệ")
    if row["observed_date"]:
        observed = _day(row["observed_date"])
        if observed is None:
            wrong.append("observed_date phải có dạng YYYY-MM-DD")
        elif observed > today:
            wrong.append("observed_date ở tương lai")
    ids = dish_ids(row)
    if len(ids) != len(set(ids)):
        wrong.append("dish_ids lặp lại một mã")
    return wrong


def _price_problems(row: Row, today: date) -> list[str]:
    wrong = _common(row, PRICE_COLUMNS, today)
    for name, allowed in (
        ("price_type", PRICE_TYPES),
        ("evidence_level", EVIDENCE_LEVELS),
        ("form", FORMS),
    ):
        if row[name] and row[name] not in allowed:
            wrong.append(f"{name} phải là một trong {sorted(allowed)}")
    amounts = {name: number(row[name]) for name in ("price_vnd", "quantity", "price_per_kg")}
    for name, amount in amounts.items():
        if row[name] and not amount:
            wrong.append(f"{name} phải là số dương, không có dấu phân cách hàng nghìn")
    price, quantity, per_kg = amounts.values()
    if price and quantity and per_kg:
        if factor := UNITS_PER_KG.get(row["unit"].lower()):
            expected = price / quantity * factor
            # Prices per kg may be rounded to a whole đồng, nothing coarser.
            if abs(expected - per_kg) > 1:
                wrong.append(f"price_per_kg là {per_kg:.0f}, tính lại ra {expected:.0f}")
        elif row["unit"] and not row["conversion_note"]:
            wrong.append(f"đơn vị {row['unit']!r} cần conversion_note để biết cách đổi ra kg")
    if row["source_date"]:
        dated, observed = _day(row["source_date"]), _day(row["observed_date"])
        if dated is None:
            wrong.append("source_date phải có dạng YYYY-MM-DD hoặc để trống")
        elif observed and dated > observed:
            wrong.append("source_date sau observed_date")
    return wrong


def _yield_problems(row: Row, today: date) -> list[str]:
    wrong = _common(row, YIELD_COLUMNS, today)
    if row["species_match"] and row["species_match"] not in SPECIES_MATCHES:
        wrong.append(f"species_match phải là một trong {sorted(SPECIES_MATCHES)}")
    value = number(row["value"])
    if row["value"] and not value:
        wrong.append("value phải là số dương")
    if row["measure"] and row["measure"] not in MEASURES:
        wrong.append(f"measure phải là một trong {sorted(MEASURES)}")
    elif row["measure"]:
        unit, highest = MEASURES[row["measure"]]
        if row["unit"] and row["unit"] != unit:
            wrong.append(f"unit của {row['measure']} phải là {unit!r}")
        if value and value > highest:
            wrong.append(f"value {value:g} vượt mức cao nhất ({highest:g})")
    return wrong


def _read(
    path: Path, columns: Sequence[str], check: Callable[[Row, date], list[str]], today: date
) -> Table:
    if not path.is_file():
        return Table(False, (), 0, (Problem(path.name, 0, "chưa có file"),))
    try:
        with path.open(encoding="utf-8-sig", newline="") as file:
            lines = [
                (index, line)
                for index, line in enumerate(csv.reader(file, strict=True), 1)
                if any(cell.strip() for cell in line)
            ]
    except (UnicodeDecodeError, csv.Error):
        message = "không đọc được: cần CSV mã UTF-8, dấu ngoặc kép đóng đủ"
        return Table(True, (), 0, (Problem(path.name, 0, message),))
    if not lines:
        return Table(True, (), 0, (Problem(path.name, 0, "file rỗng, chưa có dòng tiêu đề"),))
    if lines[0][1] != list(columns):
        message = f"tiêu đề phải là: {','.join(columns)}"
        return Table(True, (), 0, (Problem(path.name, lines[0][0], message),))

    good, problems, seen = [], [], set[str]()
    for index, cells in lines[1:]:
        if len(cells) != len(columns):
            message = f"có {len(cells)} ô, cần {len(columns)}"
            problems.append(Problem(path.name, index, message))
            continue
        row = {name: cell.strip() for name, cell in zip(columns, cells, strict=True)}
        wrong = check(row, today)
        if row["observation_id"] in seen:
            wrong.append(f"observation_id {row['observation_id']!r} bị trùng")
        seen.add(row["observation_id"])
        problems += [Problem(path.name, index, message) for message in wrong]
        if not wrong:
            good.append(row)
    if len(lines) == 1:
        problems.append(Problem(path.name, 1, "chưa có quan sát nào", is_error=False))
    return Table(True, tuple(good), len(lines) - 1, tuple(problems))


def _shared_sources(rows: Sequence[Row], file: str) -> list[Problem]:
    """A holdout from a seller already used for calibration would not be independent."""
    problems = []
    for name, get, is_error in (
        ("seller_group", lambda row: row["seller_group"].casefold(), True),
        ("tên miền", lambda row: web_host(row["source_url"]), False),
    ):
        used = defaultdict(set)
        for row in rows:
            used[row["ingredient_id"], get(row)].add(row["collection"])
        problems += [
            Problem(
                file, 0, f"{ingredient}: {name} {who!r} có ở cả calibration và holdout", is_error
            )
            for (ingredient, who), collections in used.items()
            if len(collections) > 1
        ]
    return problems


def read_prices(folder: Path = DATA_DIR, today: date | None = None) -> Table:
    table = _read(folder / PRICES_FILE, PRICE_COLUMNS, _price_problems, today or date.today())
    shared = _shared_sources(table.rows, PRICES_FILE)
    return Table(table.present, table.rows, table.read, (*table.problems, *shared))


def read_yields(folder: Path = DATA_DIR, today: date | None = None) -> Table:
    return _read(folder / YIELDS_FILE, YIELD_COLUMNS, _yield_problems, today or date.today())
