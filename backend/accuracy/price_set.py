"""Builds price set V2 and judges V1 and V2 on the same rows from sellers neither has used.

    python -m accuracy.price_set build     writes price_reference_v2.csv from the calibration rows
    python -m accuracy.price_set check     fails when that file is not what the rows give
    python -m accuracy.price_set compare   V1 against V2 on the verification rows

The rules were written down before the rows were read: docs/accuracy/PRICE_V2_PROTOCOL.md. The app
keeps using V1; nothing here changes it.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import sys
from collections import Counter, defaultdict
from collections.abc import Callable, Collection, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, replace
from io import StringIO
from pathlib import Path
from statistics import median
from typing import Any

from accuracy.algorithm import demo_cases
from accuracy.data_files import origin
from accuracy.input_data import (
    INGREDIENTS,
    PRECOOKED_INGREDIENTS,
    Match,
    Target,
    coverage,
    demo_dishes,
    metric,
)
from accuracy.observations import DATA_DIR, UNITS_PER_KG, number, web_host
from smart_buffet.modules.optimizer.engine.domain.policy import (
    DEFAULT_POLICY,
    EatingStyle,
    Scenario,
)
from smart_buffet.modules.optimizer.engine.use_cases.evaluation import Evaluator
from smart_buffet.shared.models import Dish, PriceReference

VERSION = "v2.1-2026-12-28"
FOLDER = DATA_DIR / "v2"
CALIBRATION, VERIFICATION = "price_evidence.csv", "price_verification.csv"
RIGHTS, REFERENCE = "source_rights.csv", "price_reference_v2.csv"

COLUMNS = [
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
GRADES = {"", "lon", "nho", "UNKNOWN"}
READ_METHODS = {"direct", "ai_reader", "ai_reader_twice", "not_read"}
# What the goods are when bought. Prices of different states are never the same price.
STATES = {
    "live": "song",
    "chilled": "tuoi_mat",
    "frozen": "dong_lanh",
    "cut": "so_che",
    "fillet": "so_che",
    "cooked": "che_bien_san",
    "unspecified": "UNKNOWN",
}
STATUSES = {
    "read",  # new rows
    "match",
    "price_changed",
    "different_product",
    "contradictory",
    "page_gone",
    "blocked",
    "not_read_rights",
}
READABLE = {"read", "match", "price_changed", "different_product", "contradictory"}
YES_NO = ("type_ok", "unit_explicit", "several_prices_unclear", "promo")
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
WIDEST_PIECE = 1.5  # R3
RESAMPLES = 2000
MIN_SELLERS_FOR_SPREAD = 4

Row = Mapping[str, str]


@dataclass(frozen=True)
class Spec:
    """What a V2 price is the price of. Sizes are in `unit`; without them any size counts."""

    label: str
    forms: frozenset[str]
    low: float | None = None
    high: float | None = None
    unit: str = ""
    species: str | None = None  # set where another species has another price
    grade: str = ""


def _spec(label: str, forms: str, *size: Any, **kind: Any) -> Spec:
    return Spec(label, frozenset(forms.split()), *size, **kind)


# Section 3 of the protocol. `unspecified` is allowed where the form hardly moves the price.
SPECS = {
    "SEA01": _spec("sống, nguyên con, 20-35 con/kg", "live", 20, 35, "con_per_kg"),
    "SEA03": _spec("sống, 3-5 con/kg", "live", 3, 5, "con_per_kg"),
    "SEA04": _spec("hấp sẵn, nguyên con", "cooked"),
    "SEA05": _spec("cua thịt, sống, 300-700 g/con", "live", 300, 700, "g_each"),
    "SEA06": _spec("hấp sẵn, nguyên con", "cooked"),
    "SEA07L": _spec(
        "mực ống lớn, đến 10 con/kg, nguyên con chưa làm sạch, ướp hoặc đông lạnh",
        "chilled frozen unspecified",
        grade="lon",
    ),
    "SEA07S": _spec(
        "mực ống nhỏ, từ 12 con/kg, nguyên con chưa làm sạch, ướp hoặc đông lạnh",
        "chilled frozen unspecified",
        grade="nho",
    ),
    "SEA08": _spec("còn vỏ", "live chilled unspecified"),
    "SEA09": _spec("sống, 40-70 con/kg", "live", 40, 70, "con_per_kg"),
    "SEA10": _spec(
        "ngao sần còn vỏ, 10-20 con/kg",
        "live chilled unspecified",
        10,
        20,
        "con_per_kg",
        species="ngao_san",
    ),
    "SEA11": _spec("ngao trắng còn vỏ", "live chilled unspecified", species="ngao_trang"),
    "FIS01": _spec("sashimi đã cắt lát", "cut"),
    "FIS03": _spec("sashimi đã cắt lát hoặc cắt khối", "cut"),
    "MEA01": _spec("cắt lát, nhập khẩu, không phải wagyu", "cut frozen chilled unspecified"),
    "MEA03": _spec("tươi hoặc mát, trong nước", "chilled cut unspecified"),
    "MEA04": _spec("tươi hoặc mát, trong nước", "chilled cut unspecified"),
    "MEA05": _spec("phi lê, tươi hoặc mát, trong nước", "chilled fillet cut unspecified"),
    "MEA06": _spec("nguyên cánh, chưa chế biến", "chilled frozen cut unspecified"),
    "VEG01": _spec("tươi, không hữu cơ", "chilled unspecified"),
    "VEG02": _spec("tươi, không hữu cơ", "chilled unspecified"),
    "VEG03": _spec("tươi, không hữu cơ", "chilled cut unspecified"),
    "STA02": _spec("há cảo tôm, đông lạnh hoặc mát", "chilled frozen unspecified"),
    "DES01": _spec("thành phẩm", "chilled unspecified"),
    "DES02": _spec("nguyên quả, ruột đỏ", "chilled unspecified"),
    "DES03": _spec("hộp hoặc cây", "frozen unspecified"),
}
SQUID = "SEA07"  # rows that do not tell the size keep this id, which has no price
SQUID_SIZES = ("SEA07L", "SEA07S")
DISH_OF = {
    **{i: (dish_id, False) for dish_id, i in INGREDIENTS.items() if i != SQUID},
    **dict.fromkeys(SQUID_SIZES, ("muc", False)),
    **{ingredient: (dish_id, True) for dish_id, ingredient in PRECOOKED_INGREDIENTS.items()},
}
# The menu does not say which clam or which size of squid is served (D-70, D-71). Nobody may guess,
# so these dishes have no V2 price even though V2 prices each kind.
KIND_UNKNOWN = frozenset({"ngao", "ngheu", "muc"})
EVIDENCE = {0: "NONE", 1: "SINGLE", 2: "WEAK"}


class DataError(ValueError):
    """The files do not say what the rules need."""


def read_table(path: Path, columns: Sequence[str]) -> list[Row]:
    with path.open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file, strict=True)
        if reader.fieldnames != list(columns):
            raise DataError(f"{path.name}: tiêu đề phải là {','.join(columns)}")
        rows: list[Row] = list(reader)
    for line, row in enumerate(rows, 2):
        if None in row or None in row.values():
            raise DataError(f"{path.name}:{line}: sai số ô")
    return rows


def price_per_kg(row: Row) -> float | None:
    price, quantity = number(row["price_vnd"]), number(row["quantity"])
    factor = UNITS_PER_KG.get(row["unit"])
    return price / quantity * factor if price and quantity and factor else None


def problems(rows: Sequence[Row], name: str) -> list[str]:
    """Rows that cannot be read as the data dictionary says. Not the same as rows left out."""
    wrong, seen = [], set[str]()
    for line, row in enumerate(rows, 2):
        found = []
        if row["observation_id"] in seen:
            found.append("observation_id bị trùng")
        seen.add(row["observation_id"])
        if row["status"] not in STATUSES:
            found.append("status không hợp lệ")
        if row["form"] not in STATES:
            found.append("form không hợp lệ")
        if row["read_method"] not in READ_METHODS:
            found.append("read_method không hợp lệ")
        if (row["status"] in READABLE) == (row["read_method"] == "not_read"):
            found.append("status và read_method trái nhau")
        if row["commercial_grade"] not in GRADES:
            found.append("commercial_grade không hợp lệ")
        squid = {"SEA07L": "lon", "SEA07S": "nho", SQUID: "UNKNOWN"}.get(row["ingredient_id"], "")
        if row["commercial_grade"] != squid:
            found.append("commercial_grade không khớp ingredient_id")
        if row["ingredient_id"] in SPECS and web_host(row["source_url"]) is None:
            found.append("source_url không hợp lệ")
        found += [f"{key} phải là yes hoặc no" for key in YES_NO if row[key] not in ("yes", "no")]
        sizes = [number(row[key]) for key in ("size_low", "size_high") if row[key]]
        if row["size_unit"] not in ("", "con_per_kg", "g_each") or None in sizes:
            found.append("cỡ không hợp lệ")
        elif bool(row["size_unit"]) != (len(sizes) == 2):
            found.append("cỡ cần đủ hai cận và đơn vị")
        if row["status"] in READABLE and row["unit_explicit"] == "yes" and not price_per_kg(row):
            found.append("ghi có đơn vị nhưng không tính được giá mỗi kg")
        wrong += [f"{name}:{line}: {message}" for message in found]
    return wrong


def size_in(row: Row, unit: str) -> float | None:
    """The middle of the range printed on the page, in the unit of the specification."""
    low, high = number(row["size_low"]), number(row["size_high"])
    if not low or not high:
        return None
    middle = (low + high) / 2
    return middle if row["size_unit"] == unit else 1000 / middle


RIGHTS_REASON = "quyền dữ liệu"
UNCLEAR_PRICES = "R4 nhiều giá không rõ quy cách"
NO_FORM, NO_SIZE, OTHER_SIZE = "R5 không ghi dạng hàng", "R5 không ghi cỡ", "R5 khác cỡ"


def broken_rules(row: Row, usable_sellers: Callable[[str], bool]) -> Iterator[str]:
    """Every rule of the protocol a row breaks. Never looks at how high the price is."""
    if not usable_sellers(row["seller_group"]) or row["status"] == "not_read_rights":
        yield RIGHTS_REASON
    if row["status"] not in READABLE or not row["price_quote"] or not row["price_vnd"]:
        yield "R1 không đọc được giá trên trang"
    if row["price_type"] != "retail":
        yield "R6 không phải giá bán lẻ"
    if row["unit_explicit"] != "yes":
        yield "R2 đơn vị không ghi rõ"
    if row["piece_g_low"]:
        low, high = number(row["piece_g_low"]), number(row["piece_g_high"])
        if not low or not high or high > low * WIDEST_PIECE:
            yield "R3 khối lượng một con không rõ"
    if row["several_prices_unclear"] == "yes":
        yield UNCLEAR_PRICES
    spec = SPECS.get(row["ingredient_id"])
    if spec is None:
        squid = row["ingredient_id"] == SQUID
        yield "R5 mực ống không rõ cỡ" if squid else "R5 nguyên liệu ngoài phạm vi"
        return
    if row["type_ok"] != "yes":
        yield "R5 khác loại"
    if spec.species and row["species"] != spec.species:
        yield "R5 không rõ loài" if row["species"] == "UNKNOWN" else "R5 khác loài"
    if row["form"] not in spec.forms:
        yield NO_FORM if row["form"] == "unspecified" else "R5 khác dạng hàng"
    if spec.low is not None and spec.high is not None:
        size = size_in(row, spec.unit)
        if size is None:
            yield NO_SIZE
        elif not spec.low <= size <= spec.high:
            yield OTHER_SIZE


def by_seller(rows: Iterable[Row]) -> dict[str, dict[str, float]]:
    """ingredient -> seller -> the middle of that seller's prices."""
    found: dict[str, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    for row in rows:
        if (amount := price_per_kg(row)) is not None:
            found[row["ingredient_id"]][row["seller_group"]].append(amount)
    return {
        ingredient: {seller: median(prices) for seller, prices in sellers.items()}
        for ingredient, sellers in found.items()
    }


@dataclass(frozen=True)
class Data:
    calibration: list[Row]
    verification: list[Row]
    usable: frozenset[str]

    def reason(self, row: Row) -> str | None:
        return next(broken_rules(row, self.usable.__contains__), None)

    def passes(self, row: Row, allowed: Collection[str] = ()) -> bool:
        """Whether a row breaks no rule but the allowed ones."""
        return all(reason in allowed for reason in broken_rules(row, self.usable.__contains__))


def load(folder: Path = FOLDER, *, verification: bool = True) -> Data:
    calibration = read_table(folder / CALIBRATION, COLUMNS)
    judged = read_table(folder / VERIFICATION, COLUMNS) if verification else []
    rights = read_table(folder / RIGHTS, RIGHTS_COLUMNS)
    wrong = problems(calibration, CALIBRATION) + problems(judged, VERIFICATION)
    known = {row["seller_group"] for row in rights}
    wrong += [
        f"{row['observation_id']}: nơi bán {row['seller_group']} chưa có trong {RIGHTS}"
        for row in (*calibration, *judged)
        if row["seller_group"] not in known
    ]
    for key in ("seller_group", "source_url"):
        used = {_owner(row[key]) for row in calibration}
        shared = {_owner(row[key]) for row in judged} & used
        wrong += [f"{who} có ở cả hai tập" for who in sorted(filter(None, shared))]
    if wrong:
        raise DataError("\n".join(wrong))
    return Data(
        calibration, judged, frozenset(r["seller_group"] for r in rights if r["use"] == "yes")
    )


def _owner(value: str) -> str:
    return web_host(value) or ("" if "/" in value else value.casefold())


def build(data: Data) -> list[dict[str, Any]]:
    counted = [row for row in data.calibration if data.reason(row) is None]
    sellers, names = by_seller(counted), {dish.id: dish.name for dish in demo_dishes()}
    result = []
    for ingredient, spec in SPECS.items():
        prices = sellers.get(ingredient, {})
        rows = [row for row in counted if row["ingredient_id"] == ingredient]
        dish_id, precooked = DISH_OF[ingredient]
        dates = sorted(row["read_date"] for row in rows)
        result.append(
            {
                "version": VERSION,
                "ingredient_id": ingredient,
                "dish_id": dish_id,
                "dish_name": names[dish_id],
                "precooked": "yes" if precooked else "no",
                "dish_kind_known": "no" if dish_id in KIND_UNKNOWN else "yes",
                "specification": spec.label,
                "states": "|".join(sorted({STATES[row["form"]] for row in rows})),
                "price_per_kg": int(round(median(prices.values()), -3)) if prices else "",
                "low": round(min(prices.values())) if prices else "",
                "high": round(max(prices.values())) if prices else "",
                "evidence": EVIDENCE.get(len(prices), "SUPPORTED"),
                "sellers": len(prices),
                "observations": len(rows),
                "cities": "|".join(sorted({row["city"] for row in rows})),
                "read_from": dates[0] if dates else "",
                "read_to": dates[-1] if dates else "",
                "seller_groups": "|".join(sorted(prices)),
                "observation_ids": "|".join(row["observation_id"] for row in rows),
            }
        )
    return result


def as_csv(rows: Sequence[Mapping[str, Any]]) -> str:
    out = StringIO()
    writer = csv.DictWriter(out, list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def v1_prices() -> dict[str, float]:
    dishes, prices = {dish.id: dish for dish in demo_dishes()}, {}
    for ingredient, (dish_id, precooked) in DISH_OF.items():
        dish = dishes[dish_id]
        if price := dish.precooked_price if precooked else dish.price:
            prices[ingredient] = float(price.price_per_kg)
    return prices


def v2_prices(folder: Path = FOLDER) -> dict[str, float]:
    with (folder / REFERENCE).open(encoding="utf-8", newline="") as file:
        rows = [row for row in csv.DictReader(file) if row["price_per_kg"]]
    return {row["ingredient_id"]: float(row["price_per_kg"]) for row in rows}


def matches(prices: Mapping[str, float], seen: Mapping[str, Mapping[str, float]]) -> list[Match]:
    groups = {dish.id: dish.group.value for dish in demo_dishes()}
    return [
        Match(
            Target(ingredient, DISH_OF[ingredient][0], groups[DISH_OF[ingredient][0]], value),
            seen[ingredient],
            len(seen[ingredient]),
        )
        for ingredient, value in sorted(prices.items())
        if seen.get(ingredient)
    ]


def score(prices: Mapping[str, float], seen: Mapping[str, Mapping[str, float]]) -> dict[str, Any]:
    found = matches(prices, seen)
    low, high = (float(DEFAULT_POLICY.scenarios[s].price) for s in (Scenario.LOW, Scenario.HIGH))
    return {**metric(found), "coverage": coverage(found, low, high)}


Sellers = Mapping[str, Mapping[str, float]]  # ingredient -> seller -> price


def _redrawn(sellers: Sellers, rng: random.Random) -> dict[str, float]:
    """The middle prices had other shops been drawn: whole shops, as one shop prices many things."""
    names = sorted({seller for prices in sellers.values() for seller in prices})
    times = Counter(rng.choices(names, k=len(names)))
    return {
        ingredient: median([p for s, p in prices.items() for _ in range(times[s])])
        for ingredient, prices in sellers.items()
        if any(times[s] for s in prices)
    }


def resampled(
    v1: Mapping[str, float],
    v2: Mapping[str, float],
    seen: Sellers,
    seed: int,
    calibration: Sellers | None = None,
) -> dict[str, Any]:
    """95% ranges. Without `calibration` only the verification shops are drawn again. With it,
    the shops V2 was built from and the list of ingredients are too, which is the honest width."""
    rng = random.Random(f"price-v2/{seed}")  # noqa: S311 - reproducible, not secret
    drawn: dict[str, list[float]] = defaultdict(list)
    for _ in range(RESAMPLES):
        sets, observed = {"v1": v1, "v2": v2}, _redrawn(seen, rng)
        chosen = list(observed)
        if calibration is not None:
            sets["v2"] = _redrawn(calibration, rng)
            chosen = [i for i in rng.choices(chosen, k=len(chosen)) if i in sets["v2"]]
        if not chosen:
            continue
        total, wape = sum(observed[i] for i in chosen), {}
        for name, prices in sets.items():
            errors = [prices[i] - observed[i] for i in chosen]
            wape[name] = sum(map(abs, errors)) / total
            drawn[f"{name}_wape"].append(wape[name])
            drawn[f"{name}_bias"].append(sum(errors) / total)
        drawn["v2_minus_v1_wape"].append(wape["v2"] - wape["v1"])
    return {
        name: [sorted(v)[len(v) // 40], sorted(v)[-(len(v) // 40) - 1]] for name, v in drawn.items()
    }


# Rows breaking R2 have no unit, so no price per kg: that rule cannot be loosened.
LOOSER = {
    "kèm dòng không ghi cỡ": (NO_SIZE,),
    "kèm dòng khác cỡ và không ghi cỡ": (NO_SIZE, OTHER_SIZE),
    "kèm dòng không ghi dạng hàng": (NO_FORM,),
    "kèm dòng nhiều giá không rõ quy cách": (UNCLEAR_PRICES,),
}
# The independent review found these pages less clear than their rows say. They stay in the main
# result, which was fixed before any price was seen, and are left out of a variant.
DISPUTED = frozenset({"PV001", "PV097"})


def compare(folder: Path = FOLDER, seed: int = 25) -> dict[str, Any]:
    """Both sets on the same dishes and rows. Dishes only one set prices are listed apart."""
    data = load(folder)
    v1, v2 = v1_prices(), v2_prices(folder)
    reasons = {row["observation_id"]: data.reason(row) for row in data.verification}

    def observed(*allowed: str, without: Collection[str] = ()) -> dict[str, dict[str, float]]:
        rows = [
            row
            for row in data.verification
            if data.passes(row, allowed) and row["observation_id"] not in without
        ]
        return {i: s for i, s in by_seller(rows).items() if i in v1 and i in v2}

    def both(seen: Mapping[str, Mapping[str, float]]) -> dict[str, Any]:
        shared = {i: (v1[i], v2[i]) for i in seen}
        return {
            "v1": score({i: pair[0] for i, pair in shared.items()}, seen),
            "v2": score({i: pair[1] for i, pair in shared.items()}, seen),
        }

    main = observed()
    everything = by_seller(
        row for row in data.verification if reasons[row["observation_id"]] is None
    )
    without = {i: both({k: v for k, v in main.items() if k != i}) for i in main}
    middle = {i: median(sellers.values()) for i, sellers in main.items()}
    squid = [middle[i] for i in SQUID_SIZES if i in middle]
    used = [row for row in data.calibration if data.reason(row) is None]
    off = {
        name: {i: abs(prices[i] - middle[i]) for i in middle}
        for name, prices in (("v1", v1), ("v2", v2))
    }
    return {
        "version": VERSION,
        "rows": {
            "verification": len(data.verification),
            "counted": sum(reason is None for reason in reasons.values()),
            "left_out": dict(sorted(Counter(filter(None, reasons.values())).items())),
        },
        "main": both(main),
        "ranges_95": resampled(v1, v2, main, seed) if main else {},
        "ranges_95_all_sources": resampled(v1, v2, main, seed, by_seller(used)) if main else {},
        "variants": {
            **{name: both(observed(*rules)) for name, rules in LOOSER.items()},
            "bỏ dòng tranh cãi PV001, PV097": both(observed(without=DISPUTED)),
        },
        "leave_one_dish_out": {
            i: {name: found[name].get("wape") for name in ("v1", "v2")}
            for i, found in without.items()
        },
        "dishes": [
            {
                "ingredient_id": i,
                "dish_id": DISH_OF[i][0],
                "v1": v1[i],
                "v2": v2[i],
                "observed": middle[i],
                "sellers": len(sellers),
                "error_share": {
                    name: errors[i] / (sum(errors.values()) or 1) for name, errors in off.items()
                },
            }
            for i, sellers in sorted(main.items())
        ],
        "not_compared": {
            "observed_but_not_in_both_sets": sorted(set(everything) - set(main)),
            "in_v2_but_not_observed": sorted(set(v2) - set(main)),
            "in_v1_but_not_in_v2": sorted(set(v1) - set(v2)),
        },
        "v2_with_other_choices": other_choices(data, main),
        "seller_spread": seller_spread(data),
        "verdicts": {
            "v2, giá thiếu giữ V1": verdict_changes(v2, middle),
            "v2, giá thiếu để trống": verdict_changes(v2, middle, missing_stays=False),
            "giá quan sát, giá thiếu giữ V1": verdict_changes(
                # Either size of squid may be served. The dearer one is kinder to the ticket.
                middle | ({SQUID: max(squid)} if squid else {}),
                middle,
            ),
        },
    }


def other_choices(data: Data, seen: Sellers) -> dict[str, Any]:
    """V2 as it would be had a judgement call gone the other way. Never written to a file."""
    rows = [row for row in data.calibration if data.passes(row, {NO_FORM})]
    prices = {i: median(sellers.values()) for i, sellers in by_seller(rows).items()}
    return {
        "kèm dòng không ghi dạng hàng": score({i: p for i, p in prices.items() if i in seen}, seen)
    }


def seller_spread(data: Data) -> dict[str, Any]:
    """How far one shop is from the middle of the others. Not a floor for the error of a price set:
    the middle of several shops is usually off by less."""
    rows = [r for r in (*data.calibration, *data.verification) if data.reason(r) is None]
    gaps = {}
    for ingredient, sellers in sorted(by_seller(rows).items()):
        if len(sellers) >= MIN_SELLERS_FOR_SPREAD:
            others = {s: median(p for o, p in sellers.items() if o != s) for s in sellers}
            gaps[ingredient] = median(abs(p / others[s] - 1) for s, p in sellers.items())
    return {"by_ingredient": gaps, "median": median(gaps.values()) if gaps else None}


def repriced(dish: Dish, prices: Mapping[str, float], *, missing_stays: bool = True) -> Dish:
    """The dish with other prices. One that is not there stays as it is, or becomes missing: never
    0. A dish whose kind the menu does not tell has no price in `prices`, unless given by dish."""

    def new(old: PriceReference | None, ingredient: str | None) -> PriceReference | None:
        known = ingredient in prices and (dish.id not in KIND_UNKNOWN or ingredient == SQUID)
        if old is None or ingredient is None or not known:
            return old if missing_stays else None
        return replace(old, price_per_kg=int(prices[ingredient]))

    return replace(
        dish,
        price=new(dish.price, INGREDIENTS.get(dish.id)),
        precooked_price=new(dish.precooked_price, PRECOOKED_INGREDIENTS.get(dish.id)),
    )


def verdict_changes(
    prices: Mapping[str, float], checked: Collection[str] = (), *, missing_stays: bool = True
) -> dict[str, Any]:
    """How much swapping the set moves the advice on the sample menus. Effect, not correctness.

    `checked` are the ingredients whose price some verification shop also gave: the share of a
    menu's value outside them rests on numbers nobody has checked.
    """
    evaluator, total, changed = Evaluator(DEFAULT_POLICY), 0, Counter[str]()
    ratios, shares, favourable, below = [], [], 0, 0
    checked_dishes = {DISH_OF[i][0] for i in checked if not DISH_OF[i][1]}
    for case, price in demo_cases():
        menu = [repriced(dish, prices, missing_stays=missing_stays) for dish in case.dishes]
        for style in EatingStyle:
            before = evaluator.evaluate(case.dishes, price, case.profile, style)
            after = evaluator.evaluate(menu, price, case.profile, style)
            total += 1
            if before.verdict is not after.verdict:
                changed[f"{before.verdict.value} -> {after.verdict.value}"] += 1
            if before.verdict.is_favourable:
                favourable += 1
                below += after.is_conclusive and after.value.base < price
            if before.value.base:
                ratios.append(after.value.base / before.value.base)
                seen = sum(item.value for item in before.items if item.dish.id in checked_dishes)
                shares.append(seen / before.value.base)
    return {
        "situations": total,
        "changed": sum(changed.values()),
        "changes": dict(changed.most_common()),
        "favourable_with_v1": favourable,
        "of_those_now_below_ticket": below,
        "median_value_ratio": median(ratios) if ratios else None,
        "median_checked_share_of_value": median(shares) if shares else None,
    }


def describe(result: Mapping[str, Any]) -> str:
    rows = result["rows"]
    lines = [
        f"SO SÁNH V1 VÀ {result['version']} trên {rows['counted']}/{rows['verification']} dòng.",
        *(f"  loại {count}: {reason}" for reason, count in rows["left_out"].items()),
    ]
    for title, pair in (
        ("Kết quả chính", result["main"]),
        *result["variants"].items(),
        ("V2 nếu chọn khác khi lập (cùng tập kiểm chứng)", result["v2_with_other_choices"]),
    ):
        lines.append(title)
        for name, m in pair.items():
            c = m["coverage"]
            if m["status"] != "measured":
                lines.append(f"  {name}: NOT MEASURABLE, {m['reason']}")
                continue
            lines.append(
                f"  {name}: MAE {m['mae']:,.0f}, WAPE {m['wape']:.1%}, bias {m['bias']:+.1%}, "
                f"coverage {c['inside']}/{c['n_dish_source_pairs']} "
                f"({m['n_dishes']} giá, {m['n_independent_sources']} nơi bán)"
            )
    for key, title in (("ranges_95", "nơi bán"), ("ranges_95_all_sources", "mọi nguồn")):
        lines += [f"  95% ({title}) {n}: {a:+.1%} .. {b:+.1%}" for n, (a, b) in result[key].items()]
    lines += [
        f"  {d['dish_id']} {d['ingredient_id']}: quan sát {d['observed']:,.0f} ({d['sellers']}), "
        f"v1 {d['v1'] / d['observed'] - 1:+.0%}, v2 {d['v2'] / d['observed'] - 1:+.0%}, "
        f"góp {d['error_share']['v1']:.0%} và {d['error_share']['v2']:.0%} tổng sai số"
        for d in result["dishes"]
    ]
    lines.append(f"  Bỏ một giá: {json.dumps(result['leave_one_dish_out'])}")
    lines += [f"  {name}: {', '.join(v) or '-'}" for name, v in result["not_compared"].items()]
    lines.append(f"Một nơi bán lệch so với các nơi còn lại: {json.dumps(result['seller_spread'])}")
    for name, v in result["verdicts"].items():
        lines.append(f"Đổi kết luận nếu dùng {name}: {v['changed']}/{v['situations']}, {v}")
    return "\n".join(lines)


def main(arguments: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Lập và so sánh bộ giá tham chiếu V2.")
    parser.add_argument("command", choices=("build", "check", "compare"))
    parser.add_argument("--folder", type=Path, default=FOLDER)
    parser.add_argument("--json", type=Path)
    options = parser.parse_args(arguments)
    print(origin(options.folder))
    try:
        if options.command == "compare":
            result = compare(options.folder)
            print(describe(result))
            if options.json:
                result = {"origin": origin(options.folder), **result}
                text = json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True)
                options.json.write_text(text + "\n", encoding="utf-8")
            return 0
        # Building must work, and be reviewed, before anyone opens the verification rows.
        data = load(options.folder, verification=False)
        text, path = as_csv(build(data)), options.folder / REFERENCE
        if options.command == "build":
            path.write_text(text, encoding="utf-8")
        elif not path.is_file() or path.read_text("utf-8") != text:
            print(f"LỖI: {REFERENCE} không khớp dữ liệu hiệu chỉnh. Chạy lại lệnh build.")
            return 1
        reasons = Counter(data.reason(row) or "tính" for row in data.calibration)
        for reason, count in sorted(reasons.items()):
            print(f"  {count:4d}  {reason}")
    except (DataError, OSError) as error:
        print(f"LỖI: {error}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
