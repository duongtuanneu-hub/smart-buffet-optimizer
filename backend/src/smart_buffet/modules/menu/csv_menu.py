"""Reads a menu from CSV. A bad line never blocks a good one.

Columns: ten_mon, nhom, gia_kg, gram_phan, and optionally ty_le_an_duoc (percent).
Imported dishes have no allergen answers, so a diner with an allergy sees none of them suggested
until the restaurant has been asked.
"""

from __future__ import annotations

import csv
import io
from collections.abc import Mapping
from dataclasses import dataclass

from smart_buffet.modules.menu.limits import MAX_BYTES
from smart_buffet.modules.menu.models import merge_duplicates
from smart_buffet.shared.errors import ValidationError
from smart_buffet.shared.models import Dish, DishGroup, PriceReference, Provenance

MAX_ROWS = 500
REQUIRED = ("ten_mon", "nhom", "gia_kg", "gram_phan")
OPTIONAL = ("ty_le_an_duoc",)
GROUPS = {
    "giap_xac": DishGroup.CRUSTACEAN,
    "nhuyen_the": DishGroup.MOLLUSC,
    "ca": DishGroup.FISH,
    "thit": DishGroup.MEAT,
    "rau": DishGroup.VEGETABLE,
    "tinh_bot": DishGroup.STARCH,
    "dimsum": DishGroup.DIMSUM,
    "trang_mieng": DishGroup.DESSERT,
}


@dataclass(frozen=True, slots=True)
class RowError:
    line: int
    column: str
    message: str


@dataclass(frozen=True, slots=True)
class CsvRow:
    line: int
    has_ratio: bool  # False: the edible share is our assumption of 100%, not the file's


@dataclass(frozen=True, slots=True)
class CsvMenu:
    dishes: tuple[Dish, ...]
    errors: tuple[RowError, ...]
    duplicates: tuple[Dish, ...]
    rows: Mapping[str, CsvRow]  # by dish id


class _BadCell(Exception):
    def __init__(self, column: str, message: str) -> None:
        self.column = column
        self.message = message


def parse_csv_menu(content: bytes) -> CsvMenu:
    if len(content) > MAX_BYTES:
        raise ValidationError("file", "is larger than 2 MB")
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ValidationError("file", "must be UTF-8") from None

    reader = csv.reader(io.StringIO(text, newline=""), strict=True)
    dishes: list[Dish] = []
    errors: list[RowError] = []
    origins: dict[str, CsvRow] = {}
    try:
        header = tuple(cell.strip().lower() for cell in next(reader, ()))
        if (
            len(set(header)) != len(header)
            or not set(REQUIRED) <= set(header)
            or not set(header) <= {*REQUIRED, *OPTIONAL}
        ):
            raise ValidationError("header", f"must be {','.join(REQUIRED)}[,{OPTIONAL[0]}]")
        rows = 0
        for cells in reader:
            line = reader.line_num
            if not any(cell.strip() for cell in cells):
                continue
            rows += 1
            if rows > MAX_ROWS:
                raise ValidationError("file", f"has more than {MAX_ROWS} dishes")
            if len(cells) != len(header):
                errors.append(RowError(line, "", f"cần {len(header)} cột, có {len(cells)}"))
                continue
            row = {name: cell.strip() for name, cell in zip(header, cells, strict=True)}
            try:
                dish = _dish(row, f"csv-{line}")
            except _BadCell as bad:
                errors.append(RowError(line, bad.column, bad.message))
                continue
            dishes.append(dish)
            origins[dish.id] = CsvRow(line, bool(row.get("ty_le_an_duoc")))
    except csv.Error:
        raise ValidationError("file", "is not valid CSV") from None
    unique, repeated = merge_duplicates(dishes)
    return CsvMenu(unique, tuple(errors), repeated, origins)


def _dish(row: dict[str, str], dish_id: str) -> Dish:
    group = GROUPS.get(row["nhom"].lower())
    if group is None:
        raise _BadCell("nhom", f"phải là một trong: {', '.join(GROUPS)}")
    price = _whole(row, "gia_kg", 10_000_000)
    portion = _whole(row, "gram_phan", 5000)
    ratio = _whole(row, "ty_le_an_duoc", 100)
    try:
        return Dish(
            id=dish_id,
            name=row["ten_mon"],
            group=group,
            price=None if price is None else PriceReference(price, Provenance.USER),
            portion_g=portion,
            portion_provenance=Provenance.USER,
            edible_ratio=1.0 if ratio is None else ratio / 100,
        )
    except ValidationError:
        raise _BadCell("ten_mon", "phải có từ 1 đến 200 ký tự") from None


def _whole(row: dict[str, str], column: str, maximum: int) -> int | None:
    """Empty means unknown, which is not 0."""
    text = row.get(column, "")
    if not text:
        return None
    if not (text.isascii() and text.isdigit() and len(text) <= 9 and 0 < int(text) <= maximum):
        raise _BadCell(column, f"phải là số nguyên từ 1 đến {maximum}, hoặc để trống")
    return int(text)
