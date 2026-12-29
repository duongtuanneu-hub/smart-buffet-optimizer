"""Made-up observations with a known answer: `python -m accuracy.synthetic FOLDER`.

Tests and CI read these, so that no price of a real shop has to be in the repository (D-84). The
shops, prices and weights are invented, by simple arithmetic and without looking at the real ones.
They prove that the sums are right and say nothing about how accurate the product is.

Every price that has to count lies around a middle chosen beforehand, further above it than below,
so that an average gives another answer. Some sizes lie exactly on the edge of what is allowed.
Beside them stand rows that break exactly one rule each, five times too dear: whoever forgets a
rule gets another price than `Truth` says.
"""

from __future__ import annotations

import argparse
import csv
import shutil
import sys
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path

from accuracy.data_files import DATA, MADE_UP, REFERENCE, ROOT
from accuracy.input_data import COMPARABLE_FORMS, INGREDIENTS, PRECOOKED_INGREDIENTS, demo_dishes
from accuracy.observations import PRICE_COLUMNS, PRICES_FILE, YIELD_COLUMNS, YIELDS_FILE
from accuracy.price_set import (
    CALIBRATION,
    COLUMNS,
    RIGHTS,
    RIGHTS_COLUMNS,
    SPECS,
    SQUID,
    VERIFICATION,
    Spec,
    as_csv,
    build,
    load,
)
from accuracy.price_set import REFERENCE as BUILT

DAY = "2026-12-28"
REFERENCE_COLUMNS = [
    "ingredient_id",
    "ingredient_name",
    "category",
    "alternative_names",
    "generic_aliases",
    "unit",
    "reference_price",
    "price_low",
    "price_high",
    "currency",
    "price_type",
    "price_per_kg",
    "edible_ratio",
    "edible_ratio_source",
    "portion_weight_g",
    "portion_source",
    "source_url",
    "source_url_2",
    "source_date",
    "observed_date",
    "confidence",
    "assumptions",
    "missing_fields",
]
# The public files of the ledger. They hold no price, so the real ones are used.
LEDGER_FILES = (
    "manifest.json",
    "ingredients.csv",
    "specs.csv",
    "codes.csv",
    "dish_ingredients.csv",
)
# How far the shops of one price are from its middle.
SPREAD: Mapping[int, tuple[float, ...]] = {
    0: (),
    1: (0,),
    2: (-0.1, 0.1),
    3: (-0.1, 0, 0.3),
    4: (-0.2, -0.1, 0.1, 0.6),
    5: (-0.2, -0.1, 0, 0.1, 0.5),
}
PACKS = {"gói nhỏ": 0.9, "gói vừa": 1, "gói to": 1.6}  # of one shop; the middle one is its price
# Number of shops by specification, in turn. The lengths differ, so all combinations occur.
CALIBRATION_SHOPS, VERIFICATION_SHOPS = (3, 5, 4, 2, 1, 0, 3), (3, 2, 1, 4, 0)
TOO_DEAR = 5
NOT_ALLOWED, ONLY_WRONG = "cam", "sai"  # shops: terms that forbid, and nothing but bad rows
NEWSPAPER, NO_SITE = "bao", "khong-trang"  # read elsewhere, and a shop without a site


@dataclass
class Truth:
    """What the programs must find in the files."""

    v2: dict[str, int] = field(default_factory=dict)
    sellers: dict[str, int] = field(default_factory=dict)
    low: dict[str, int] = field(default_factory=dict)
    high: dict[str, int] = field(default_factory=dict)
    counted: dict[str, list[str]] = field(default_factory=dict)  # the rows behind each V2 price
    observed: dict[str, int] = field(default_factory=dict)  # by the verification shops
    holdout_prices: dict[str, int] = field(default_factory=dict)  # by dish
    holdout_shares: dict[str, float] = field(default_factory=dict)
    observations: int = 0  # of the two files the ledger imports
    elsewhere: set[str] = field(default_factory=set)  # rows not read on the page of their shop


def _host(shop: str) -> str:
    return f"{shop}.example.vn"


def _shop(collection: str, name: str | int) -> str:
    return f"mau-{collection}-{name}"


# -- Price set V2 and the ledger ---------------------------------------------------------------


def _good(ingredient: str, spec: Spec) -> dict[str, str]:
    """A row that breaks no rule."""
    low, high = (f"{size:g}" if size else "" for size in (spec.low, spec.high))
    forms = sorted(spec.forms - {"unspecified"}) or ["unspecified"]
    return {
        "ingredient_id": ingredient,
        "status": "read",
        "form": forms[0],
        "size_low": low,
        "size_high": high,
        "size_unit": spec.unit,
        "type_ok": "yes",
        "city": "Thành phố mẫu",
        "quantity": "1",
        "unit": "kg",
        "unit_explicit": "yes",
        "several_prices_unclear": "no",
        "promo": "no",
        "in_stock": "yes",
        "price_type": "retail",
        "read_date": DAY,
        "species": spec.species or "",
        "commercial_grade": spec.grade,
        "read_method": "direct",
    }


def _sizes(spec: Spec) -> list[dict[str, str]]:
    """Sizes that are allowed: the middle on the upper edge, on the lower one, and in between."""
    if spec.low is None or spec.high is None:
        return [{}]
    step = spec.low / 4
    return [
        {"size_low": f"{edge - step:g}", "size_high": f"{edge + step:g}"}
        for edge in (spec.high, spec.low)
    ] + [{}]


def _wrong(spec: Spec) -> list[dict[str, str]]:
    """Changes that each break one rule and nothing else."""
    found = [
        {"price_quote": ""},
        {"price_type": "wholesale"},
        {"unit_explicit": "no"},
        {"piece_g_low": "200", "piece_g_high": "500"},
        {"several_prices_unclear": "yes"},
        {"type_ok": "no"},
        {"seller_group": NOT_ALLOWED},
        {"form": "cooked" if "cooked" not in spec.forms else "live"},
    ]
    if "unspecified" not in spec.forms:
        found.append({"form": "unspecified"})
    if spec.low is not None and spec.high is not None:
        found.append({"size_low": "", "size_high": "", "size_unit": ""})
        found.append({"size_low": f"{spec.high * 2:g}", "size_high": f"{spec.high * 3:g}"})
        # Partly inside, the middle just outside.
        step = spec.low / 4
        for edge, off in ((spec.high, 0.02), (spec.low, -0.02)):
            middle = edge * (1 + off)
            found.append({"size_low": f"{middle - step:g}", "size_high": f"{middle + step:g}"})
        # The same in the other unit: only a program that converts it sees that it is too small.
        other = "g_each" if spec.unit == "con_per_kg" else "con_per_kg"
        found.append(
            {"size_low": f"{250 / spec.low:.1f}", "size_high": f"{300 / spec.low:.1f}"}
            | {"size_unit": other}
        )
    if spec.species:
        found += [{"species": "UNKNOWN"}, {"species": "khac"}]
    return found


def _observations(
    collection: str, shops: Sequence[int], factors: Sequence[int], truth: Truth
) -> list[dict[str, str]]:
    """`factors` are per cent of the first price of each specification."""
    rows: list[dict[str, str]] = []
    middles = truth.v2 if collection == "c" else truth.observed

    def add(shop: str, price: float, row: Mapping[str, str], **changed: str) -> str:
        name = f"G{collection.upper()}{len(rows) + 1:03d}"
        shop = _shop(collection, row.get("seller_group", shop))
        amount = f"{round(price)}"
        rows.append(
            {"observation_id": name, "product_name": f"Hàng mẫu {name}", "price_quote": amount}
            | {"price_vnd": amount, "source_url": f"https://{_host(shop)}/{name.lower()}"}
            | dict(row)
            | {"seller_group": shop}
            | changed
        )
        return name

    for n, (ingredient, spec) in enumerate(SPECS.items()):
        thousands = (100_000 + 40_000 * n) * factors[n % len(factors)] // 100
        middle, rounded = (thousands + 380, thousands) if n % 2 else (thousands - 380, thousands)
        good, count = _good(ingredient, spec), shops[n % len(shops)]
        if count:
            middles[ingredient] = rounded if collection == "c" else middle
        rows_of_price = []
        for k, off in enumerate(SPREAD[count]):
            price = middle * (1 + off)
            row = good | _sizes(spec)[k % len(_sizes(spec))]
            if (n + k) % 3 == 0:  # sold by half a kilogram
                rows_of_price.append(add(str(k), price / 2, row, quantity="500", unit="g"))
            elif (n + k) % 3 == 1:  # one shop, several sizes of pack: it still counts once
                for pack, times in PACKS.items():
                    changed = {"product_name": f"Gói mẫu {n}", "comment": pack}
                    rows_of_price.append(add(str(k), price * times, row, **changed))
            else:
                rows_of_price.append(add(str(k), price, row, promo="yes"))
        if collection == "c":
            truth.sellers[ingredient] = count
            truth.counted[ingredient] = rows_of_price
            if count:
                truth.low[ingredient] = round(middle * (1 + min(SPREAD[count])))
                truth.high[ingredient] = round(middle * (1 + max(SPREAD[count])))
        for wrong in _wrong(spec):
            add(ONLY_WRONG, middle * TOO_DEAR, {**good, **wrong})
    first, dear = _good("SEA01", SPECS["SEA01"]), 9_000_000
    add(ONLY_WRONG, dear, first, ingredient_id="SEA02")
    squid = _good(SQUID, SPECS["SEA07L"])
    add(ONLY_WRONG, dear, squid, commercial_grade="UNKNOWN")
    unread = {"status": "blocked", "read_method": "not_read", "price_quote": "", "price_vnd": ""}
    add(ONLY_WRONG, 0, first, **unread, quantity="", unit="", unit_explicit="no")
    if collection == "c":
        no_unit = {"quantity": "", "unit": "", "unit_explicit": "no"}
        page = f"https://{_host('bao-mau')}/gia"
        for shop in (NEWSPAPER, NO_SITE, NO_SITE):
            truth.elsewhere.add(add(shop, dear, first, source_url=page, **no_unit))
    truth.observations += len(rows)
    return rows


def _rights(rows: Iterable[Mapping[str, str]]) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    rights, findings = [], []
    for n, shop in enumerate(sorted({row["seller_group"] for row in rows})):
        kind = shop.split("-", 2)[2]
        usable = kind not in (NOT_ALLOWED, NO_SITE)
        rights.append(
            {
                "seller_group": shop,
                "host": "" if kind == NO_SITE else _host(shop),
                "robots_status": "none",
                "terms_summary": "nơi bán giả lập",
                "use": "yes" if usable else "no",
                "checked_date": DAY,
            }
        )
        silent = "silent" if n % 2 else "not_found"
        findings.append(
            {"seller_group": shop, "finding": "forbids" if kind == NOT_ALLOWED else silent}
        )
    return rights, findings


# -- The first collection: prices and edible shares by dish ------------------------------------


def _holdout(truth: Truth) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    prices: list[dict[str, str]] = []
    shares: list[dict[str, str]] = []

    def price(dish: str, code: str, form: str, shop: str, amount: float, /, **changed: str) -> None:
        name = f"GP{len(prices) + 1:03d}"
        value = f"{round(amount)}"
        prices.append(
            {
                "observation_id": name,
                "ingredient_id": code,
                "ingredient_name": f"Hàng mẫu {code}",
                "dish_ids": dish,
                "form": form,
                "price_type": "retail",
                "seller": f"Nơi bán {shop}",
                "seller_group": shop,
                "price_vnd": value,
                "quantity": "1",
                "unit": "kg",
                "price_per_kg": value,
                "source_url": f"https://{_host(shop)}/{name.lower()}",
                "observed_date": DAY,
                "evidence_level": "page",
                "collection": "holdout",
            }
            | changed
        )

    def share(dish: str, code: str, shop: str, value: float, /, **changed: str) -> None:
        shares.append(
            {
                "observation_id": f"GY{len(shares) + 1:03d}",
                "ingredient_id": code,
                "ingredient_name": f"Hàng mẫu {code}",
                "dish_ids": dish,
                "measure": "edible_ratio",
                "value": f"{value:.4g}",
                "unit": "tỷ lệ",
                "species_in_source": "loài mẫu",
                "species_match": "same",
                "source_name": f"Nguồn {shop}",
                "source_url": f"https://{_host(shop)}/{len(shares) + 1}",
                "observed_date": DAY,
                "collection": "holdout",
            }
            | changed
        )

    dishes = {dish.id: dish for dish in demo_dishes()}
    kinds = [(dish, code, False) for dish, code in INGREDIENTS.items()]
    kinds += [(dish, code, True) for dish, code in PRECOOKED_INGREDIENTS.items()]
    dear = 9_000_000
    for n, (dish, code, precooked) in enumerate(kinds):
        middle = 60_000 + 30_000 * n
        forms = COMPARABLE_FORMS.get(dish, frozenset({"chilled"}))
        form = "cooked" if precooked else min(forms - {"unspecified"})
        count = n % 4  # some dishes have no holdout
        if count:
            truth.holdout_prices[dish + (" (hấp sẵn)" if precooked else "")] = middle
        for k, off in enumerate(SPREAD[count]):
            shop = _shop("h", (n + k) % 5)
            for times in PACKS.values():
                price(dish, code, form, shop, middle * (1 + off) * times)
        bad = _shop("h", ONLY_WRONG)
        source = dishes[dish].precooked_price if precooked else dishes[dish].price
        used = source.source_url if source and source.source_url else f"https://{_host('bang')}/x"
        for changed in (
            {"note": "KHÔNG TÍNH: thử"},
            {"note": "SNIPPET: thử"},
            {"evidence_level": "snippet"},
            {"price_type": "wholesale"},
            {"form": "live" if precooked else "cooked"},
            {"ingredient_id": "SEA99"},
            {"source_url": used},
        ):
            price(dish, code, form, bad, dear, **changed)
        price(dish, code, form, _shop("d", n % 3), dear, collection="calibration")
        if precooked:
            continue
        middle_share = 0.2 + 0.02 * n
        if count:
            truth.holdout_shares[dish] = middle_share
        for k, off in enumerate(SPREAD[count]):
            share(dish, code, _shop("t", (n + k) % 5), middle_share * (1 + off))
        for changed in (
            {"note": "KHÔNG TÍNH: thử"},
            {"measure": "cooking_yield"},
            {"species_match": "proxy"},
            {"ingredient_id": "SEA99"},
            {"source_url": f"https://{_host('bang')}/x"},
            {"collection": "calibration"},
        ):
            share(dish, code, bad, 0.99, **changed)
    price("chao-tom-hum", "SEA12", "live", _shop("h", ONLY_WRONG), dear)  # a dish without a price
    price("", "SEA12", "live", _shop("h", ONLY_WRONG), dear)
    return prices, shares


def _reference() -> list[dict[str, str]]:
    codes = sorted({*INGREDIENTS.values(), *PRECOOKED_INGREDIENTS.values()})
    return [
        {"ingredient_id": code, "ingredient_name": f"Hàng mẫu {code}", "reference_price": "1000"}
        | {"price_low": "1000", "price_high": "1000", "source_url": f"https://{_host('bang')}/gia"}
        for code in codes
    ]


# -- Files -------------------------------------------------------------------------------------


def _write(path: Path, columns: Sequence[str], rows: Iterable[Mapping[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, columns, restval="", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def write(root: Path) -> Truth:
    """Fills an empty folder with the layout of the repository."""
    if root.exists() and any(root.iterdir()):
        raise FileExistsError(f"{root}: thư mục phải trống")
    truth, data = Truth(), root / DATA
    calibration = _observations("c", CALIBRATION_SHOPS, (100,), truth)
    # The other shops are cheaper or dearer, so that V2 has an error known beforehand.
    verification = _observations("v", VERIFICATION_SHOPS, (80, 120, 50, 80, 100, 90), truth)
    rights, findings = _rights([*calibration, *verification])
    prices, shares = _holdout(truth)
    for name, columns, rows in (
        (f"v2/{CALIBRATION}", COLUMNS, calibration),
        (f"v2/{VERIFICATION}", COLUMNS, verification),
        (f"v2/{RIGHTS}", RIGHTS_COLUMNS, rights),
        ("ledger/terms_findings.csv", ["seller_group", "finding", "note"], findings),
        (PRICES_FILE, PRICE_COLUMNS, prices),
        (YIELDS_FILE, YIELD_COLUMNS, shares),
    ):
        _write(data / name, columns, rows)
    _write(root / REFERENCE, REFERENCE_COLUMNS, _reference())
    for name in LEDGER_FILES:
        shutil.copy(ROOT / DATA / "ledger" / name, data / "ledger" / name)
    # The labels come from the program, the figures do not: else `price_set check` would compare
    # the program with itself.
    expected = [
        row
        | {
            "price_per_kg": truth.v2.get(name := row["ingredient_id"], ""),
            "low": truth.low.get(name, ""),
            "high": truth.high.get(name, ""),
            "sellers": truth.sellers[name],
            "observations": len(truth.counted[name]),
            "observation_ids": "|".join(truth.counted[name]),
        }
        for row in build(load(data / "v2"))
    ]
    (data / "v2" / BUILT).write_text(as_csv(expected), encoding="utf-8")
    (root / MADE_UP).write_text(
        "Mọi giá, nơi bán và tỷ lệ trong thư mục này là GIẢ LẬP, do accuracy.synthetic tạo ra.\n",
        encoding="utf-8",
    )
    return truth


def main(arguments: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Tạo dữ liệu giả lập cho test và CI.")
    parser.add_argument("folder", type=Path, help="thư mục mới hoặc trống")
    folder = parser.parse_args(arguments).folder
    try:
        truth = write(folder)
    except OSError as error:
        print(f"LỖI: {error}")
        return 1
    print(f"Đã tạo dữ liệu GIẢ LẬP: {truth.observations} quan sát, {len(truth.v2)} giá V2.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
