"""Made-up observations with a known answer: `python -m accuracy.synthetic FOLDER`.

Tests and CI read these, so that no price of a real shop has to be in the repository (D-84). The
shops, prices and weights are invented, by simple arithmetic and without looking at the real ones.
They prove that the sums are right and say nothing about how accurate the product is.

Every price that has to count lies around a middle chosen beforehand, further above it than below,
so that an average gives another answer. Some sizes lie exactly on the edge of what is allowed.
Beside them stand rows of every kind that break exactly one rule each and are far too dear: whoever
forgets a rule, or skips it for some rows, gets another price than `Truth` says.
"""

from __future__ import annotations

import argparse
import csv
import shutil
import sys
from collections.abc import Collection, Iterable, Iterator, Mapping, Sequence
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
)
from accuracy.price_set import REFERENCE as BUILT

DAY, DAY_BEFORE = "2026-12-28", "2026-12-27"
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
PORTION_COLUMNS = [
    "id",
    "dish_or_type",
    "value_low",
    "value_high",
    "unit",
    "what_is_measured",
    "source_name",
    "source_url",
    "observed_date",
    "quote",
    "note",
]
# The public files of the ledger.They hold no price, so the real ones are used.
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
# What says nothing against a row. The original rows that count held most of these values, so a
# program that refuses one of them must be found out here as well.
FINE = {
    "status": ("read", "match", "price_changed", "contradictory", "different_product"),
    "read_method": ("direct", "ai_reader", "ai_reader_twice"),
    "in_stock": ("yes", "no", "unknown"),
}
# The labels of `price_reference_v2.csv`, written down here and not taken from the program.
STATE_OF_FORM = {
    "live": "song",
    "chilled": "tuoi_mat",
    "frozen": "dong_lanh",
    "cut": "so_che",
    "fillet": "so_che",
    "cooked": "che_bien_san",
    "unspecified": "UNKNOWN",
}
EVIDENCE_OF_SHOPS = {0: "NONE", 1: "SINGLE", 2: "WEAK"}  # from three on: SUPPORTED
STEAMED = {"SEA04", "SEA06"}
KIND_NOT_KNOWN = {  # the dish, which the ledger does not tie to these
    "SEA07L": {"dish_id": "muc", "dish_name": "Mực nướng sa tế"},
    "SEA07S": {"dish_id": "muc", "dish_name": "Mực nướng sa tế"},
    "SEA10": {"dish_id": "ngao", "dish_name": "Ngao hấp Thái"},
    "SEA11": {"dish_id": "ngheu", "dish_name": "Nghêu nướng phô mai"},
}
BUILT_COLUMNS = [
    "version",
    "ingredient_id",
    "dish_id",
    "dish_name",
    "precooked",
    "dish_kind_known",
    "specification",
    "states",
    "price_per_kg",
    "low",
    "high",
    "evidence",
    "sellers",
    "observations",
    "cities",
    "read_from",
    "read_to",
    "seller_groups",
    "observation_ids",
]
# Of one shop: how dear for its weight, and the weight. The middle one is the price of the shop.
PACKS = {"gói nhỏ": (0.9, 250, "g"), "gói vừa": (1, 2, "kg"), "gói to": (1.6, 1.5, "kg")}
VERSION = "v2.1-2026-12-28"
# Also harmless: every price has rows with each of these weights, kinds (where the specification
# asks for none) and ways to print a price. The original rows had them too.
WEIGHTS = (
    ("83.3", "g"),
    ("100", "g"),
    ("150", "g"),
    ("200", "g"),
    ("250", "g"),
    ("300", "g"),
    ("300.0", "g"),
    ("350.0", "g"),
    ("400", "g"),
    ("571.4", "g"),
    ("750", "g"),
    ("900", "g"),
    ("500", "g"),
    ("1", "kg"),
    ("2.5", "kg"),
    ("3.75", "kg"),
)
KINDS = (
    "UNKNOWN",
    "ca_hoi",
    "ca_ngu",
    "cua_bien",
    "ghe_xanh",
    "hau",
    "muc_ong",
    "oc_huong",
    "tom_su",
)
QUOTES = ("{:,}₫", "Giá: {:,}đ/kg", "Khay - {:,} đ", "{:,} VND/Gói", "{}")
# Number of shops by specification, in turn. The lengths differ, so all combinations occur. The
# original rows gave these no price either; those with other forms or shops must have one.
CALIBRATION_SHOPS, VERIFICATION_SHOPS = (3, 5, 4, 2, 1, 1, 3), (3, 2, 1, 4, 5, 2)
NOT_CALIBRATED, NOT_VERIFIED = {"VEG02", "DES02"}, {"SEA04", "SEA11", "STA02"}
TOO_DEAR = 5  # and then half of that or more, see `_harmless`
# Which of the harmless rows each wrong one is made from. Together they have every value of `FINE`,
# goods on promotion and not, and both units: no rule may be skipped for one kind of row.
WRONG_TURNS = (0, 3, 7, 11, 14)
NOT_ALLOWED, ONLY_WRONG = "cam", "sai"  # shops: terms that forbid, and nothing but bad rows
NEWSPAPER, NO_SITE = "bao", "khong-trang"  # read elsewhere, and a shop without a site


@dataclass
class Truth:
    """What the programs must find in the files."""

    v2: dict[str, int] = field(default_factory=dict)
    sellers: dict[str, int] = field(default_factory=dict)
    low: dict[str, int] = field(default_factory=dict)
    high: dict[str, int] = field(default_factory=dict)
    # The rows behind each V2 price.
    counted: dict[str, list[dict[str, str]]] = field(default_factory=dict)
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
    """Sizes that are allowed: the middle on the upper edge, on the lower one, the whole range, and
    a part of it. Where the specification asks for none, any size, and none."""
    if spec.low is None or spec.high is None:
        return [
            {"size_low": "5", "size_high": "8", "size_unit": "con_per_kg"},
            {"size_low": "", "size_high": "", "size_unit": ""},
            {"size_low": "200", "size_high": "900", "size_unit": "g_each"},
        ]
    step, part = spec.low / 4, (spec.high - spec.low) / 4
    ranges = [(edge - step, edge + step) for edge in (spec.high, spec.low)]
    ranges += [(spec.low, spec.high), (spec.low + part, spec.high - part)]
    return [{"size_low": f"{low:g}", "size_high": f"{high:g}"} for low, high in ranges]


def _harmless(spec: Spec, price: float) -> Iterator[tuple[float, dict[str, str]]]:
    """More rows of a shop that count, with the amount to pay. Half are far below its price per
    kilogram and half far above, so that the price stays and nothing is hidden by rounding."""
    forms, sizes = sorted(spec.forms), _sizes(spec)
    for n, (quantity, unit) in enumerate(WEIGHTS):
        kilograms = float(quantity) / (1000 if unit == "g" else 1)
        amount = round(price * (1.7 if n % 2 else 0.5) * kilograms)
        quote = QUOTES[n % len(QUOTES)].format(amount).replace(",", "." if n % 3 else ",")
        row = {"quantity": quantity, "unit": unit, "price_quote": quote, **sizes[n % len(sizes)]}
        row |= {"form": forms[n % len(forms)], "promo": "yes" if n % 4 > 1 else "no"}
        for (column, values), turn in zip(FINE.items(), (n, n, n // 3), strict=True):
            row[column] = values[turn % len(values)]
        if n % 5 == 1:
            row["product_name"] = f'Hàng mẫu "loại {n}", tươi (khay) - giao trong ngày, có chọn'
        if n % 4 < 2:
            row["source_date"] = "2026-12-20"
        if n % 3 == 1:
            row["comment"] = "Trang ghi thêm: giá đã gồm thuế"
        if n % 3 == 0:  # the widest range that is still clear, and one that is narrower
            row |= {"piece_g_low": "200", "piece_g_high": "250" if n % 2 else "300"}
        if not spec.species and n < len(KINDS):
            row["species"] = KINDS[n]
        yield amount, row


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
    collection: str,
    shops: Sequence[int],
    without: Collection[str],
    factors: Sequence[int],
    truth: Truth,
) -> list[dict[str, str]]:
    """`without` have no price; `factors` are per cent of the first price of each specification."""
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
        thousands = (40_000 + 40_000 * n) * factors[n % len(factors)] // 100
        middle, rounded = (thousands + 380, thousands) if n % 2 else (thousands - 380, thousands)
        good = _good(ingredient, spec)
        count = 0 if ingredient in without else shops[n % len(shops)]
        if count:
            middles[ingredient] = rounded if collection == "c" else middle
        first_row, forms = len(rows), sorted(spec.forms)
        for k, off in enumerate(SPREAD[count]):
            price = middle * (1 + off)
            row = good | _sizes(spec)[k % len(_sizes(spec))]
            form = forms[(n + k + (collection == "v")) % len(forms)]
            row |= {"form": form, "city": f"Thành phố mẫu {k % 2}"}
            row |= {"read_date": DAY if k % 2 else DAY_BEFORE}
            # Three numbers that do not go up together, so that all combinations come by.
            turns = (n + k, n // 3 + k, n // 2 + 2 * k)
            for (column, values), turn in zip(FINE.items(), turns, strict=True):
                row[column] = values[turn % len(values)]
            # Most shops sell many things, some only one.
            shop = f"rieng-{n}" if k == 0 and n % 5 == 2 else str(k)
            way = (n + k) % 5
            if way == 0:  # sold by half a kilogram
                add(shop, price / 2, row, quantity="500", unit="g")
            elif way == 1:  # one shop, several sizes of pack: it still counts once
                for pack, (times, amount, unit) in PACKS.items():
                    changed = {"product_name": f"Gói mẫu {n}", "comment": pack}
                    changed |= {"quantity": f"{amount}", "unit": unit}
                    weight = amount / 1000 if unit == "g" else amount
                    add(shop, price * times * weight, row, **changed)
            elif way == 2:
                add(shop, price, row, promo="yes")
            else:  # an even number of prices: the shop has the mean of the two in the middle
                step = int(price) // 20
                for steps in (-1, 1) if way == 3 else (-2, -1, 1, 5):
                    add(shop, price + steps * step, row)
            if k == n % count:
                for amount, changed in _harmless(spec, price):
                    add(shop, amount, row, **changed)
        if collection == "c":
            truth.sellers[ingredient] = count
            truth.counted[ingredient] = rows[first_row:]
            if count:
                truth.low[ingredient] = round(middle * (1 + min(SPREAD[count])))
                truth.high[ingredient] = round(middle * (1 + max(SPREAD[count])))
        varied = list(_harmless(spec, middle * TOO_DEAR))
        for number, wrong in enumerate(_wrong(spec)):
            for turn in WRONG_TURNS:
                amount, changed = varied[turn]
                row = {**good, **changed, **wrong}
                if "product_name" in changed:  # two rows of one product would hide each other
                    row["product_name"] += f", kiểu {number}"
                add(ONLY_WRONG, amount, row)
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
            for times, _, _ in PACKS.values():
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
    prices = {"reference_price": "87650", "price_low": "76540", "price_high": "98760"}
    return [
        {"ingredient_id": code, "ingredient_name": f"Hàng mẫu {code}", **prices}
        | {"source_url": f"https://{_host('bang')}/gia"}
        for code in codes
    ]


def _portions() -> list[dict[str, str]]:
    """One read at a shop that also gave prices, one read elsewhere."""
    return [
        {"id": f"GB{n}", "dish_or_type": "Món mẫu", "value_low": "100", "value_high": "150"}
        | {"unit": "g/người", "source_url": f"https://{host}/khau-phan", "observed_date": DAY}
        for n, host in enumerate((_host(_shop("c", 0)), "khau-phan.example.vn"), 1)
    ]


# -- Files -------------------------------------------------------------------------------------


def _write(path: Path, columns: Sequence[str], rows: Iterable[Mapping[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, columns, restval="", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def _names(ledger: Path) -> dict[str, dict[str, object]]:
    """The columns that describe each price, in the order of the table. From the public files of
    the ledger, not from `price_set`: else `check` would compare the program with itself."""
    with (ledger / "specs.csv").open(encoding="utf-8", newline="") as file:
        labels = {row["spec_id"]: row["label"] for row in csv.DictReader(file)}
    with (ledger / "dish_ingredients.csv").open(encoding="utf-8", newline="") as file:
        dishes = {row["spec_id"]: row for row in csv.DictReader(file)} | KIND_NOT_KNOWN
    return {
        name: dict.fromkeys(BUILT_COLUMNS, "")
        | {"version": VERSION, "ingredient_id": name, "specification": label}
        | {key: dishes[name][key] for key in ("dish_id", "dish_name")}
        for name, label in labels.items()
    }


def _expected(name: str, truth: Truth) -> dict[str, object]:
    """What `price_set build` must say of one price."""
    rows, shops = truth.counted[name], truth.sellers[name]
    days = sorted(row["read_date"] for row in rows)
    return {
        "price_per_kg": truth.v2.get(name, ""),
        "low": truth.low.get(name, ""),
        "high": truth.high.get(name, ""),
        "sellers": shops,
        "observations": len(rows),
        "evidence": EVIDENCE_OF_SHOPS.get(shops, "SUPPORTED"),
        "precooked": "yes" if name in STEAMED else "no",
        "dish_kind_known": "no" if name in KIND_NOT_KNOWN else "yes",
        "states": "|".join(sorted({STATE_OF_FORM[row["form"]] for row in rows})),
        "cities": "|".join(sorted({row["city"] for row in rows})),
        "read_from": days[0] if days else "",
        "read_to": days[-1] if days else "",
        "seller_groups": "|".join(sorted({row["seller_group"] for row in rows})),
        "observation_ids": "|".join(row["observation_id"] for row in rows),
    }


def write(root: Path) -> Truth:
    """Fills an empty folder with the layout of the repository."""
    if root.exists() and any(root.iterdir()):
        raise FileExistsError(f"{root}: thư mục phải trống")
    truth, data = Truth(), root / DATA
    calibration = _observations("c", CALIBRATION_SHOPS, NOT_CALIBRATED, (100,), truth)
    # The other shops are cheaper or dearer, so that V2 has an error known beforehand.
    factors = (80, 120, 50, 80, 100, 90)
    verification = _observations("v", VERIFICATION_SHOPS, NOT_VERIFIED, factors, truth)
    rights, findings = _rights([*calibration, *verification])
    prices, shares = _holdout(truth)
    for name, columns, rows in (
        (f"v2/{CALIBRATION}", COLUMNS, calibration),
        (f"v2/{VERIFICATION}", COLUMNS, verification),
        (f"v2/{RIGHTS}", RIGHTS_COLUMNS, rights),
        ("ledger/terms_findings.csv", ["seller_group", "finding", "note"], findings),
        (PRICES_FILE, PRICE_COLUMNS, prices),
        (YIELDS_FILE, YIELD_COLUMNS, shares),
        ("portion_evidence.csv", PORTION_COLUMNS, _portions()),
    ):
        _write(data / name, columns, rows)
    _write(root / REFERENCE, REFERENCE_COLUMNS, _reference())
    for name in LEDGER_FILES:
        shutil.copy(ROOT / DATA / "ledger" / name, data / "ledger" / name)
    names = _names(data / "ledger")
    expected = [{**names[name], **_expected(name, truth)} for name in names]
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
