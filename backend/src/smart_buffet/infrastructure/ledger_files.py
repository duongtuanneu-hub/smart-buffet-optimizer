"""Reads a manifest and its CSV files into an `ImportBatch`. The files are never written to.

Everything in them is untrusted: whatever cannot be read becomes an error with its line, and
no message repeats a price.
"""

from __future__ import annotations

import csv
import json
import math
import re
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from datetime import date
from enum import StrEnum
from pathlib import Path
from typing import Any, TypeVar

from smart_buffet.application.ledger_quality import Issue, Level
from smart_buffet.application.price_import import ImportBatch
from smart_buffet.domain.errors import ValidationError
from smart_buffet.domain.price_ledger import (
    FORMS,
    SIZE_UNITS,
    DishIngredient,
    Ingredient,
    IngredientSpec,
    MenuDish,
    Observation,
    ReadMethod,
    ReadStatus,
    RightsCheck,
    Role,
    Source,
    TermsFinding,
    web_host,
)

MAX_FILE_BYTES = 200_000_000
MAX_CELL = 2_000
SMALLEST, LARGEST = 0.001, 1e12  # beyond these a number is a typing error, and sums may overflow
# Control characters, half characters and marks that turn the direction of the text around: on a
# terminal they could make one thing look like another.
UNPRINTABLE = re.compile("[\x00-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069\ud800-\udfff]")
KEYS = {
    "name",
    "ingredients",
    "specs",
    "codes",
    "dishes",
    "rights",
    "terms_findings",
    "roles",
    "verification_share",
    "observations",
}
OBSERVATION_COLUMNS = [
    "observation_id",
    "ingredient_id",
    "status",
    "product_name",
    "form",
    "size_low",
    "size_high",
    "size_unit",
    "type_ok",
    "city",
    "seller_group",
    "price_quote",
    "price_vnd",
    "quantity",
    "unit",
    "unit_explicit",
    "piece_g_low",
    "piece_g_high",
    "several_prices_unclear",
    "promo",
    "in_stock",
    "price_type",
    "source_url",
    "source_date",
    "read_date",
    "comment",
    "species",
    "commercial_grade",
    "read_method",
]
SPEC_COLUMNS = ("spec_id", "ingredient_id", "label", "forms")  # the others may be left out
RIGHTS_COLUMNS = [
    "seller_group",
    "host",
    "robots_status",
    "robots_detail",
    "terms_url",
    "terms_summary",
    "use",
    "checked_date",
]

Row = Mapping[str, str]
E = TypeVar("E", bound=StrEnum)


class _Reader:
    def __init__(self, folder: Path) -> None:
        self._folder = folder
        self.issues: list[Issue] = []

    def error(self, code: str, where: str, message: str) -> None:
        self.issues.append(Issue(Level.ERROR, code, where, message))

    def rows(self, name: Any, columns: Sequence[str]) -> Iterator[tuple[str, Row]]:
        """Each row with its place, for messages."""
        if name is None:
            return
        if not isinstance(name, str) or UNPRINTABLE.search(name) or Path(name).is_absolute():
            raise ValidationError("manifest", "tên file phải là đường dẫn tương đối")
        path = self._folder / name
        try:
            if path.stat().st_size > MAX_FILE_BYTES:
                raise ValidationError(path.name, "file quá lớn")
            with path.open(encoding="utf-8-sig", newline="") as file:
                reader = csv.DictReader(file, strict=True)
                missing = set(columns) - set(reader.fieldnames or ())
                if missing:
                    raise ValidationError(path.name, f"thiếu cột {', '.join(sorted(missing))}")
                for row in reader:
                    where = f"{path.name}:{reader.line_num}"
                    if None in row or None in row.values():
                        self.error("cells", where, "sai số ô")
                    elif any(
                        len(cell) > MAX_CELL or UNPRINTABLE.search(cell) for cell in row.values()
                    ):
                        self.error("cells", where, "một ô quá dài hoặc có ký tự lạ")
                    else:
                        yield where, {key: cell.strip() for key, cell in row.items()}
        except (OSError, UnicodeDecodeError, csv.Error) as error:
            raise ValidationError(path.name, "không đọc được file CSV UTF-8") from error

    def records(
        self, name: Any, columns: Sequence[str], make: Callable[[Row], Any]
    ) -> tuple[Any, ...]:
        found = []
        for where, row in self.rows(name, columns):
            try:
                found.append(make(row))
            except ValidationError as problem:
                label = row.get("observation_id") or row.get("seller_group") or ""
                self.error(problem.field, f"{where} {label}".strip(), problem.message)
        return tuple(found)


def read_manifest(path: Path) -> ImportBatch:
    """Raises ValidationError when a whole file cannot be read; single rows become issues."""
    try:
        manifest = json.loads(path.read_text("utf-8"))
    except (OSError, ValueError, RecursionError) as error:
        raise ValidationError(path.name, "không đọc được file mô tả JSON") from error
    if not isinstance(manifest, dict) or manifest.keys() - KEYS:
        raise ValidationError(path.name, f"chỉ nhận các mục {', '.join(sorted(KEYS))}")
    roles, share = manifest.get("roles", "hash"), manifest.get("verification_share")
    if roles not in ("legacy", "hash"):
        raise ValidationError("roles", "phải là legacy hoặc hash")
    if share is not None and (
        isinstance(share, bool) or not isinstance(share, int | float) or not 0 < share < 1
    ):
        raise ValidationError("verification_share", "phải nằm giữa 0 và 1")
    name = str(manifest.get("name") or path.name)[:200]
    if UNPRINTABLE.search(name):
        raise ValidationError("name", "có ký tự điều khiển")
    reader = _Reader(path.parent)
    ingredients = reader.records(
        manifest.get("ingredients"),
        ("ingredient_id", "name"),
        lambda r: Ingredient(_text(r, "ingredient_id"), _text(r, "name")),
    )
    specs = reader.records(manifest.get("specs"), SPEC_COLUMNS, _spec)
    codes = {
        **{spec.id: (spec.ingredient_id, spec.id) for spec in specs},
        **{
            row["code"]: (row["ingredient_id"], None)
            for _, row in reader.rows(manifest.get("codes"), ("code", "ingredient_id"))
        },
    }
    links = list(
        reader.rows(
            manifest.get("dishes"),
            (
                "restaurant_id",
                "restaurant_name",
                "dish_id",
                "dish_name",
                "ingredient_id",
                "spec_id",
                "state",
            ),
        )
    )
    for where, row in links:
        if not row["restaurant_id"] or not row["dish_id"]:
            reader.error("empty", where, "mã nhà hàng và mã món không được để trống")
    findings = {
        row["seller_group"]: row["finding"]
        for _, row in reader.rows(manifest.get("terms_findings"), ("seller_group", "finding"))
    }
    rights = list(reader.rows(manifest.get("rights"), RIGHTS_COLUMNS))
    observations: list[Observation] = []
    entries = manifest.get("observations", [])
    if not isinstance(entries, list) or not all(isinstance(e, dict) for e in entries):
        raise ValidationError("observations", "phải là danh sách các file")
    for entry in entries:
        if roles == "legacy":
            role = _choice(Role, str(entry.get("role")), "role")
        elif "role" in entry:
            raise ValidationError("role", "vai trò của nguồn mới do hash quyết định, không ghi tay")
        else:
            role = Role.CALIBRATION  # replaced by the role recorded for the source
        observations += reader.records(
            entry.get("file"),
            OBSERVATION_COLUMNS,
            lambda r, role=role: _observation(r, codes, role),  # type: ignore[misc]
        )
    return ImportBatch(
        name=name,
        ingredients=ingredients,
        specs=specs,
        # Each different line once; the importer refuses two names for one identifier.
        restaurants=tuple(
            dict.fromkeys((r["restaurant_id"], r["restaurant_name"]) for _, r in links)
        ),
        dishes=tuple(
            dict.fromkeys(
                MenuDish(f"{r['restaurant_id']}/{r['dish_id']}", r["restaurant_id"], r["dish_name"])
                for _, r in links
            )
        ),
        dish_ingredients=tuple(_link(r) for _, r in links if r["ingredient_id"]),
        sources=tuple(
            Source(r["seller_group"], r["seller_group"], r["host"].casefold()) for _, r in rights
        ),
        checks=tuple(_checks(reader, rights, findings)),
        observations=tuple(observations),
        legacy_roles=roles == "legacy",
        verification_share=share,
        issues=tuple(reader.issues),
    )


def read_one_observation(
    path: Path, specs: Mapping[str, IngredientSpec], ingredients: Iterable[str]
) -> Observation:
    """A CSV with one row: the replacement in a correction. The code is that of a specification,
    or of an ingredient when the specification is unknown."""
    reader = _Reader(path.parent)
    codes: dict[str, tuple[str, str | None]] = {name: (name, None) for name in ingredients}
    codes |= {spec.id: (spec.ingredient_id, spec.id) for spec in specs.values()}
    rows = reader.records(
        path.name, OBSERVATION_COLUMNS, lambda r: _observation(r, codes, Role.CALIBRATION)
    )
    if reader.issues:
        raise ValidationError(reader.issues[0].code, reader.issues[0].message)
    if len(rows) != 1:
        raise ValidationError(path.name, "cần đúng một dòng")
    found: Observation = rows[0]
    return found


# -- One row -----------------------------------------------------------------------------------


def _text(row: Row, name: str) -> str:
    if not row[name]:
        raise ValidationError(name, "không được để trống")
    return row[name]


def _number(row: Row, name: str) -> float | None:
    """Empty is missing. Zero is not a price, a size or a weight."""
    text = row.get(name, "")
    if not text:
        return None
    try:
        value = float(text)
    except ValueError:
        value = math.nan
    if not math.isfinite(value) or value <= 0 or "_" in text:
        raise ValidationError(name, "phải là số lớn hơn 0, hoặc để trống khi không có")
    if not SMALLEST <= value <= LARGEST:
        raise ValidationError(name, "số quá nhỏ hoặc quá lớn để là một giá, cỡ hay khối lượng")
    return value


def _range(row: Row, low: str, high: str) -> tuple[float | None, float | None]:
    first, last = _number(row, low), _number(row, high)
    if (first is None) != (last is None) or (first and last and first > last):
        raise ValidationError(low, "cần đủ hai cận, cận dưới không lớn hơn cận trên")
    return first, last


def _yes(row: Row, name: str) -> bool:
    if row[name] not in ("yes", "no"):
        raise ValidationError(name, "phải là yes hoặc no")
    return row[name] == "yes"


def _choice(kind: type[E], value: str, name: str) -> E:
    try:
        return kind(value)
    except ValueError as error:
        raise ValidationError(name, f"phải là một trong {', '.join(kind)}") from error


def _day(row: Row, name: str) -> str:
    text = row[name]
    try:
        if text and date.fromisoformat(text).isoformat() != text:
            raise ValueError
    except ValueError as error:
        raise ValidationError(name, "phải là ngày dạng 2026-12-31") from error
    return text


def _size_unit(row: Row) -> str:
    unit = row.get("size_unit", "")
    if unit and unit not in SIZE_UNITS:
        raise ValidationError("size_unit", f"phải là {' hoặc '.join(sorted(SIZE_UNITS))}")
    return unit


def _spec(row: Row) -> IngredientSpec:
    forms = tuple(sorted(set(_text(row, "forms").split())))
    if set(forms) - FORMS:
        raise ValidationError("forms", "có dạng hàng không trong danh sách")
    low, high = _range(row, "size_low", "size_high")
    if bool(low) != bool(_size_unit(row)):
        raise ValidationError("size_unit", "cỡ cần đủ hai cận và đơn vị")
    return IngredientSpec(
        _text(row, "spec_id"),
        _text(row, "ingredient_id"),
        _text(row, "label"),
        forms,
        low,
        high,
        _size_unit(row),
        row.get("species", ""),
        row.get("grade", ""),
    )


def _link(row: Row) -> DishIngredient:
    return DishIngredient(
        f"{row['restaurant_id']}/{row['dish_id']}",
        row["ingredient_id"],
        row["state"],
        row["spec_id"] or None,
    )


def _checks(
    reader: _Reader, rights: Sequence[tuple[str, Row]], findings: Mapping[str, str]
) -> Iterator[RightsCheck]:
    for where, row in rights:
        source = row["seller_group"]
        if source not in findings:
            continue  # nobody has read the terms, so the source stays unchecked
        try:
            yield RightsCheck(
                _text(row, "seller_group"),
                _choice(TermsFinding, findings[source], "finding"),
                row["robots_status"],
                row["robots_detail"],
                row["terms_url"],
                row["terms_summary"],
                _text(row, "checked_date") and _day(row, "checked_date"),
            )
        except ValidationError as problem:
            reader.error(problem.field, f"{where} {source}", problem.message)


def _observation(row: Row, codes: Mapping[str, tuple[str, str | None]], role: Role) -> Observation:
    code = _text(row, "ingredient_id")
    if code not in codes:
        raise ValidationError("ingredient_id", "mã chưa có quy cách hay nguyên liệu nào")
    ingredient, spec = codes[code]
    if not web_host(row["source_url"]):
        raise ValidationError("source_url", "cần địa chỉ http hoặc https, không kèm tài khoản")
    size = _range(row, "size_low", "size_high")
    piece = _range(row, "piece_g_low", "piece_g_high")
    observed = _day(row, "read_date")
    if not observed:
        raise ValidationError("read_date", "không được để trống")
    return Observation(
        id=_text(row, "observation_id"),
        source_id=_text(row, "seller_group"),
        ingredient_id=ingredient,
        spec_id=spec,
        role=role,
        status=_choice(ReadStatus, row["status"], "status"),
        product_name=row["product_name"],
        form=row["form"],
        size_low=size[0],
        size_high=size[1],
        size_unit=_size_unit(row),
        matches_spec=_yes(row, "type_ok"),
        species=row["species"],
        grade=row["commercial_grade"],
        area=row["city"],
        price_quote=row["price_quote"],
        price=_number(row, "price_vnd"),
        currency="VND",
        quantity=_number(row, "quantity"),
        unit=row["unit"],
        unit_explicit=_yes(row, "unit_explicit"),
        piece_g_low=piece[0],
        piece_g_high=piece[1],
        several_prices_unclear=_yes(row, "several_prices_unclear"),
        promo=_yes(row, "promo"),
        in_stock=row["in_stock"],
        price_type=row["price_type"],
        source_url=row["source_url"],
        posted_date=_day(row, "source_date"),
        observed_date=observed,
        read_method=_choice(ReadMethod, row["read_method"], "read_method"),
        comment=row["comment"],
    )
