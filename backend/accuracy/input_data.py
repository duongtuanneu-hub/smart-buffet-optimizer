"""Part 4: how far are the sample prices and edible shares from holdout observations?

Only holdout rows count: calibration rows may be used to choose the numbers, so agreeing with
them proves nothing. For the same reason a holdout row is dropped when it comes from a site the
catalogue number was taken from.
"""

from __future__ import annotations

import csv
import re
from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from statistics import fmean, median
from typing import Any

from accuracy.data_files import DATA_ROOT, REFERENCE
from accuracy.observations import (
    DATA_DIR,
    FORMS,
    Problem,
    Row,
    Table,
    dish_ids,
    is_counted,
    read_prices,
    read_yields,
    web_host,
)
from smart_buffet.modules.menu.json_catalog import load_demo_catalog
from smart_buffet.modules.optimizer.engine.domain.policy import DEFAULT_POLICY, Scenario
from smart_buffet.shared.models import Dish, PriceReference

REFERENCE_CSV = DATA_ROOT / REFERENCE

# Below these a figure would describe a few shops, not the prices. Chosen here, not by the owner.
MIN_DISHES, MIN_SOURCES = 5, 3
MIN_DISHES_IN_GROUP = 2

# The ingredient each sample dish is priced as: a row of docs/sprint/data/food_reference.csv.
INGREDIENTS = {
    "tom-su": "SEA01",
    "ghe": "SEA03",
    "cua": "SEA05",
    "muc": "SEA07",
    "hau": "SEA08",
    "oc-huong": "SEA09",
    "ngao": "SEA10",
    "ngheu": "SEA11",
    "ca-hoi": "FIS01",
    "ca-ngu": "FIS03",
    "ba-chi-bo": "MEA01",
    "ba-chi-heo": "MEA03",
    "suon-heo": "MEA04",
    "uc-ga": "MEA05",
    "canh-ga": "MEA06",
    "nam-kim-cham": "VEG01",
    "cai-thao": "VEG02",
    "rau-muong": "VEG03",
    "ha-cao": "STA02",
    "banh-flan": "DES01",
    "dua-hau": "DES02",
    "kem": "DES03",
}
PRECOOKED_INGREDIENTS = {"ghe": "SEA04", "cua": "SEA06"}
# Which forms compare with the sample price. For seafood the form changes the verdict
# (docs/sprint/05, 6b), so only the priced form counts. Other dishes accept any form but cooked.
COMPARABLE_FORMS = {
    **dict.fromkeys(("tom-su", "ghe", "cua", "oc-huong"), frozenset({"live"})),
    # The sample prices of these come from pages that do not name the form.
    **dict.fromkeys(("hau", "ngao", "ngheu"), frozenset({"live", "unspecified"})),
    "muc": frozenset({"chilled", "frozen", "unspecified"}),
    **dict.fromkeys(("ca-hoi", "ca-ngu"), frozenset({"cut"})),
}
RAW_FORMS = frozenset(FORMS - {"cooked"})


@dataclass(frozen=True)
class Target:
    """One catalogue number to be judged. `forms` is None where the form plays no part."""

    id: str
    dish_id: str
    group: str
    value: float
    ingredient_id: str | None = None
    forms: frozenset[str] | None = None
    used_sites: frozenset[str] = frozenset()


@dataclass(frozen=True)
class Match:
    """What independent sources say about one target: one middle value per source."""

    target: Target
    by_source: Mapping[str, float]
    observations: int

    @property
    def observed(self) -> float:
        """The middle source, so one shop with many sizes does not outvote the others."""
        return median(self.by_source.values())

    @property
    def error(self) -> float:
        return self.target.value - self.observed


def sites_by_ingredient(path: Path = REFERENCE_CSV) -> dict[str, frozenset[str]]:
    """Every site the research table read for an ingredient, for its price or its edible share."""
    if not path.is_file():
        return {}  # nothing is measured then, see `_judgeable`
    with path.open(encoding="utf-8", newline="") as file:
        return {
            row["ingredient_id"]: frozenset(
                host
                for cell in row.values()
                for url in re.findall(r"https?://[^\s;,)|]+", cell or "")
                if (host := web_host(url.rstrip(".")))
            )
            for row in csv.DictReader(file)
        }


def demo_dishes() -> tuple[Dish, ...]:
    found = {d.id: d for place in load_demo_catalog().restaurants for d in place.dishes}
    return tuple(found.values())


def _judgeable(table: Table, reference: Path) -> Table:
    """Without the research table nobody can tell which sites the catalogue itself came from, and
    rows from those would count as independent. No figure is better than that one. The public
    summary of the table (D-84) names no sites, so it does not do either."""
    if reference.is_file():
        with reference.open(encoding="utf-8", newline="") as file:
            if "source_url" in next(csv.reader(file), []):
                return table
    problem = Problem(
        reference.name, 0, "chưa có file hoặc không ghi trang nguồn, nên không biết nguồn độc lập"
    )
    return Table(False, (), 0, (*table.problems, problem))


def price_targets(dishes: Iterable[Dish], reference: Path = REFERENCE_CSV) -> list[Target]:
    sites, targets = sites_by_ingredient(reference), []

    def add(
        dish: Dish, price: PriceReference, suffix: str, forms: frozenset[str], row: str | None
    ) -> None:
        own = web_host(price.source_url) if price.source_url else None
        used = frozenset({own}) if own else sites.get(row or "", frozenset())
        value, group = price.price_per_kg, dish.group.value
        targets.append(Target(dish.id + suffix, dish.id, group, value, row, forms, used))

    for dish in dishes:
        if dish.price:
            forms = COMPARABLE_FORMS.get(dish.id, RAW_FORMS)
            add(dish, dish.price, "", forms, INGREDIENTS.get(dish.id))
        if dish.precooked_price:
            row = PRECOOKED_INGREDIENTS.get(dish.id)
            add(dish, dish.precooked_price, " (hấp sẵn)", frozenset({"cooked"}), row)
    return targets


def share_targets(dishes: Iterable[Dish], reference: Path = REFERENCE_CSV) -> list[Target]:
    sites, targets = sites_by_ingredient(reference), []
    for dish in dishes:
        if dish.is_valued:
            row = INGREDIENTS.get(dish.id)
            used, group = sites.get(row or "", frozenset()), dish.group.value
            targets.append(Target(dish.id, dish.id, group, dish.edible_ratio, row, used_sites=used))
    return targets


def why_not(target: Target, row: Row) -> str | None:
    """The reason a row says nothing independent about a target; None when it does."""
    if target.ingredient_id not in (None, row["ingredient_id"]):
        return "nguyên liệu khác"
    if target.forms is not None and row["form"] not in target.forms:
        return "khác dạng hàng"
    if web_host(row["source_url"]) in target.used_sites:
        return "cùng trang với dữ liệu mẫu"
    return None


def match(
    targets: Sequence[Target], rows: Iterable[tuple[Row, float, str]]
) -> tuple[list[Match], Counter[str]]:
    """`rows` are (row, amount, source). Also counts why (dish, row) pairs were left out."""
    found: dict[str, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    dropped: Counter[str] = Counter()
    for row, amount, source in rows:
        for dish_id in dish_ids(row):
            reasons = {t.id: why_not(t, row) for t in targets if t.dish_id == dish_id}
            for target_id, reason in reasons.items():
                if reason is None:
                    found[target_id][source].append(amount)
            if not reasons:
                dropped[f"{dish_id}: dữ liệu mẫu không có số để so"] += 1
            elif None not in reasons.values():
                dropped[f"{dish_id}: {next(filter(None, reasons.values()))}"] += 1
        if not dish_ids(row):
            dropped["nguyên liệu không thuộc món mẫu nào"] += 1
    matches = [
        Match(
            target,
            {source: median(amounts) for source, amounts in found[target.id].items()},
            sum(map(len, found[target.id].values())),
        )
        for target in targets
        if target.id in found
    ]
    return matches, dropped


def _sizes(matches: Sequence[Match]) -> dict[str, int]:
    return {
        "n_dishes": len(matches),
        "n_observations": sum(m.observations for m in matches),
        "n_independent_sources": len({source for m in matches for source in m.by_source}),
    }


def _too_few(matches: Sequence[Match], min_dishes: int) -> dict[str, Any] | None:
    sizes = _sizes(matches)
    if sizes["n_dishes"] >= min_dishes and sizes["n_independent_sources"] >= MIN_SOURCES:
        return None
    reason = f"cần ít nhất {min_dishes} món và {MIN_SOURCES} nguồn độc lập"
    return {"status": "NOT MEASURABLE", "reason": reason, **sizes}


def metric(matches: Sequence[Match], min_dishes: int = MIN_DISHES) -> dict[str, Any]:
    """Mean absolute error and its weighted share, or the reason there is no figure.

    WAPE is the total error over the total observed: unlike an average of percentages, one very
    cheap dish cannot dominate it. Bias keeps the sign: above 0 means the catalogue is too high.
    """
    if missing := _too_few(matches, min_dishes):
        return missing
    total = sum(m.observed for m in matches)
    return {
        "status": "measured",
        "mae": fmean(abs(m.error) for m in matches),
        "wape": sum(abs(m.error) for m in matches) / total,
        "bias": sum(m.error for m in matches) / total,
        **_sizes(matches),
    }


def coverage(matches: Sequence[Match], low: float, high: float) -> dict[str, Any]:
    """How often one source's number falls between the engine's cautious and hopeful one."""
    ratios = [seen / m.target.value for m in matches for seen in m.by_source.values()]
    counts = {"n_dish_source_pairs": len(ratios), "factors": [low, high]}
    if missing := _too_few(matches, MIN_DISHES):
        return {**missing, **counts}
    return {
        "status": "measured",
        "inside": sum(low <= ratio <= high for ratio in ratios),
        "below": sum(ratio < low for ratio in ratios),
        "above": sum(ratio > high for ratio in ratios),
        **_sizes(matches),
        **counts,
    }


def _report(matches: Sequence[Match], table: Table, low: float, high: float) -> dict[str, Any]:
    by_group: dict[str, list[Match]] = defaultdict(list)
    for one in matches:
        by_group[one.target.group].append(one)
    group_of = {dish.id: dish.group.value for dish in demo_dishes()}
    seen = {
        group_of.get(dish_id)
        for row in table.rows
        if row["collection"] == "holdout"
        for dish_id in dish_ids(row)
    }
    return {
        "groups_without_any_holdout": sorted(set(group_of.values()) - seen),
        "groups_with_holdout_but_nothing_comparable": sorted(
            (set(group_of.values()) & seen) - by_group.keys()
        ),
        "overall": metric(matches),
        "by_dish_group": {
            name: metric(members, MIN_DISHES_IN_GROUP) for name, members in by_group.items()
        },
        "coverage": coverage(matches, low, high),
        "dishes": [
            {
                "id": m.target.id,
                "catalogue": m.target.value,
                "observed": m.observed,
                "error_share": m.error / m.observed,
                "sources": len(m.by_source),
                "observations": m.observations,
            }
            for m in sorted(matches, key=lambda m: -abs(m.error / m.observed))
        ],
    }


def _rows(table: Table, usable: int) -> dict[str, int]:
    return {
        "read": table.read,
        "valid": len(table.rows),
        "holdout": sum(row["collection"] == "holdout" for row in table.rows),
        "usable": usable,
        "excluded_by_note": sum(not is_counted(row) for row in table.rows),
        "data_errors": sum(problem.is_error for problem in table.problems),
    }


def measure_prices(folder: Path = DATA_DIR, reference: Path = REFERENCE_CSV) -> dict[str, Any]:
    """Retail prices read on the seller's own page, against the price of the same ingredient."""
    table, left_out = _judgeable(read_prices(folder), reference), Counter[str]()
    usable = []
    for row in table.rows:
        if row["collection"] != "holdout":
            continue
        if not is_counted(row):
            left_out["ghi chú KHÔNG TÍNH hoặc SNIPPET"] += 1
        elif (row["price_type"], row["evidence_level"]) != ("retail", "page"):
            left_out["không phải giá bán lẻ đọc trên trang"] += 1
        else:
            usable.append((row, float(row["price_per_kg"]), row["seller_group"].casefold()))
    targets = price_targets(demo_dishes(), reference)
    matches, dropped = match(targets, usable)
    low, high = (DEFAULT_POLICY.scenarios[s].price for s in (Scenario.LOW, Scenario.HIGH))
    return {
        "file_present": table.present,
        "rows": _rows(table, len(usable)),
        "left_out": dict(sorted((left_out + dropped).items())),
        "catalogue_numbers": len(targets),
        **_report(matches, table, float(low), float(high)),
    }


def measure_yields(folder: Path = DATA_DIR, reference: Path = REFERENCE_CSV) -> dict[str, Any]:
    """Edible share of the weight as bought. Cooking losses are another quantity: left out."""
    table, left_out = _judgeable(read_yields(folder), reference), Counter[str]()
    usable = []
    for row in table.rows:
        if row["collection"] != "holdout":
            continue
        if not is_counted(row):
            left_out["ghi chú KHÔNG TÍNH hoặc SNIPPET"] += 1
        elif row["measure"] != "edible_ratio":
            left_out[f"đại lượng khác: {row['measure']}"] += 1
        elif row["species_match"] != "same":
            left_out[f"loài không trùng: {row['species_match']}"] += 1
        else:
            usable.append((row, float(row["value"]), web_host(row["source_url"]) or ""))
    targets = share_targets(demo_dishes(), reference)
    matches, dropped = match(targets, usable)
    # The cautious scenario assumes a larger edible share: the stomach fills up sooner.
    high, low = (DEFAULT_POLICY.scenarios[s].edible_ratio for s in (Scenario.LOW, Scenario.HIGH))
    return {
        "file_present": table.present,
        "rows": _rows(table, len(usable)),
        "left_out": dict(sorted((left_out + dropped).items())),
        "catalogue_numbers": len(targets),
        **_report(matches, table, float(low), float(high)),
    }
