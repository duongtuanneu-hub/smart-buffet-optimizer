"""Time, size and memory of the price ledger, printed as a Markdown table.

    cd backend && PYTHONPATH=src python3 -m benchmarks.benchmark_ledger

Everything is made up from a fixed seed: 1,000 dishes of 100 restaurants that share 200
ingredients. It says how long the work takes on this machine, nothing about any price, shop or
restaurant, and it is no promise about another machine. The ledger is a temporary file.
"""

from __future__ import annotations

import argparse
import platform
import random
import resource
import sqlite3
import statistics
import sys
import tempfile
import threading
import time
from collections.abc import Callable, Iterator
from contextlib import closing
from dataclasses import replace
from datetime import date, timedelta
from pathlib import Path

from smart_buffet.modules.price_ledger.ledger_backup import back_up, restore, verify
from smart_buffet.modules.price_ledger.ledger_quality import quality_report
from smart_buffet.modules.price_ledger.models import (
    DishIngredient,
    Ingredient,
    IngredientSpec,
    MenuDish,
    Observation,
    OwnerBasis,
    ReadMethod,
    ReadStatus,
    ReleaseAction,
    ReleaseRules,
    RightsBasis,
    RightsCheck,
    RightsScope,
    RightsStatus,
    Role,
    Source,
    TermsFinding,
)
from smart_buffet.modules.price_ledger.price_import import ImportBatch, PriceImporter
from smart_buffet.modules.price_ledger.price_releases import PriceReleases
from smart_buffet.modules.price_ledger.repository import SqlitePriceLedger

DISHES, RESTAURANTS, INGREDIENTS, SPECS, SHOPS = 1000, 100, 200, 300, 80
TODAY = "2026-12-28"
RULES = ReleaseRules(as_of=TODAY, min_groups=3, max_age_days=14)
FORMS = ("live", "chilled", "frozen")


def reference_batch(seed: int) -> ImportBatch:
    dice = random.Random(seed)
    specs = tuple(
        IngredientSpec(f"spec-{n:03}", f"ing-{n % INGREDIENTS:03}", f"quy cách {n}", FORMS)
        for n in range(SPECS)
    )
    dishes = tuple(
        MenuDish(f"dish-{n:04}", f"r-{n % RESTAURANTS:03}", f"món {n}") for n in range(DISHES)
    )
    links = []
    for dish in dishes:
        for spec in dice.sample(specs, dice.randint(1, 3)):
            known = spec.id if dice.random() > 0.1 else None
            links.append(DishIngredient(dish.id, spec.ingredient_id, "raw", known))
    unique = {(link.dish_id, link.ingredient_id): link for link in links}
    return ImportBatch(
        "synthetic reference",
        ingredients=tuple(
            Ingredient(f"ing-{n:03}", f"nguyên liệu {n}") for n in range(INGREDIENTS)
        ),
        specs=specs,
        restaurants=tuple((f"r-{n:03}", f"nhà hàng {n}") for n in range(RESTAURANTS)),
        dishes=dishes,
        dish_ingredients=tuple(unique.values()),
        sources=tuple(
            Source(f"shop-{n:02}", f"shop {n}", f"shop-{n:02}.example") for n in range(SHOPS)
        ),
        checks=tuple(
            RightsCheck(f"shop-{n:02}", TermsFinding.PERMITS, "allows", "", "", "", TODAY)
            for n in range(SHOPS)
        ),
        verification_share=0.25,
    )


def observations(count: int, seed: int, first: int = 0) -> tuple[Observation, ...]:
    """Prices spread around a middle for each specification. One in ten breaks a rule, and one in
    five reads a product again, sometimes without telling its specification."""
    dice = random.Random(seed)
    middles = [dice.randint(40, 900) * 1000 for _ in range(SPECS)]
    today = date.fromisoformat(TODAY)
    rows = []
    for n in range(first, first + count):
        spec, shop = dice.randrange(SPECS), f"shop-{dice.randrange(SHOPS):02}"
        readable = dice.random() > 0.1
        seen_on = (today - timedelta(days=dice.randrange(14))).isoformat()
        if rows and dice.random() < 0.2:
            again = dice.choice(rows)
            place = again.spec_id if dice.random() > 0.05 else None
            rows.append(
                replace(again, id=f"syn-{n:07}", spec_id=place, observed_date=seen_on, comment="x")
            )
            continue
        rows.append(
            Observation(
                id=f"syn-{n:07}",
                source_id=shop,
                ingredient_id=f"ing-{spec % INGREDIENTS:03}",
                spec_id=f"spec-{spec:03}",
                role=Role.CALIBRATION,
                status=ReadStatus.READ,
                product_name=f"sản phẩm {n}",
                form=dice.choice(FORMS),
                size_low=None,
                size_high=None,
                size_unit="",
                matches_spec=True,
                species="",
                grade="",
                area=dice.choice(("Hà Nội", "TP.HCM")),
                price_quote="synthetic",
                price=round(middles[spec] * dice.uniform(0.8, 1.25)),
                currency="VND",
                quantity=1 if readable else None,
                unit="kg" if readable else "",
                unit_explicit=readable,
                piece_g_low=None,
                piece_g_high=None,
                several_prices_unclear=False,
                promo=False,
                in_stock="yes",
                price_type="retail",
                source_url=f"https://{shop}.example/{n}",
                posted_date="",
                observed_date=seen_on,
                read_method=ReadMethod.AI,
            )
        )
    return tuple(rows)


def timed(work: Callable[[], object]) -> float:
    start = time.perf_counter()
    work()
    return time.perf_counter() - start


def percentiles(work: Callable[[int], object], times: int) -> str:
    spent = sorted(timed(lambda n=n: work(n)) * 1000 for n in range(times))  # type: ignore[misc]
    return f"{statistics.median(spent):.1f} / {spent[int(times * 0.95) - 1]:.1f} ms"


def peak_memory_mb() -> float:
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return peak / (1024**2 if sys.platform == "darwin" else 1024)


def measure(count: int, seed: int, folder: Path) -> Iterator[tuple[str, str]]:
    path = folder / f"{count}.sqlite3"
    ledger = SqlitePriceLedger.create(path)
    importer, releases = PriceImporter(ledger, lambda: TODAY), PriceReleases(ledger, lambda: TODAY)
    report = importer.run(reference_batch(seed), "benchmark")
    assert not report.errors, report.errors[:3]
    shops = [f"shop-{n:02}" for n in range(SHOPS)]
    releases.decide_rights(
        shops,
        RightsStatus.APPROVED,
        RightsScope.LOCAL,
        "synthetic",
        "benchmark",
        basis=RightsBasis.TERMS,
    )
    for shop in shops:
        proof = OwnerBasis.OWNERSHIP_PROOF
        releases.join_owner([shop], f"o-{shop}", "", "synthetic", "benchmark", basis=proof)
    batch = ImportBatch("synthetic prices", observations=observations(count, seed))

    dry = timed(lambda: importer.run(batch, "benchmark", dry_run=True))
    yield "Import thử (dry-run)", f"{dry:.2f} s"
    spent = timed(lambda: importer.run(batch, "benchmark"))
    yield "Import", f"{spent:.2f} s, {count / spent:,.0f} dòng/s"
    yield "Import lại cùng dữ liệu", f"{timed(lambda: importer.run(batch, 'benchmark')):.2f} s"
    yield "Kiểm tra toàn vẹn", f"{timed(ledger.damage):.2f} s"
    yield "Báo cáo chất lượng", f"{timed(lambda: quality_report(ledger, RULES)):.2f} s"
    before = size_mb(path)
    yield "Lập bản nháp", f"{timed(lambda: releases.build(RULES, 'benchmark')):.2f} s"
    yield "Mỗi bản nháp thêm vào file", f"{size_mb(path) - before:.1f} MB"
    release = releases.build(RULES, "benchmark")
    yield (
        "Tính lại bản nháp để đối chiếu",
        f"{timed(lambda: releases.reproduces(release.id)):.2f} s",
    )
    yield "Xét điều kiện phát hành", f"{timed(lambda: releases.blockers(release.id)):.2f} s"
    for action in (ReleaseAction.APPROVE, ReleaseAction.PUBLISH):
        releases.decide(release.id, action, "synthetic", "benchmark")
    yield "Hỏi bản đang có hiệu lực, p50 / p95", percentiles(lambda n: releases.active(), 20)

    def trace(n: int) -> None:
        releases.trace(f"spec-{n % SPECS:03}", RULES, release.id)

    def menu(n: int) -> None:
        with closing(sqlite3.connect(path)) as connection:
            connection.execute(MENU_PRICES, (release.id, f"r-{n % RESTAURANTS:03}")).fetchall()

    yield "Truy một giá về mọi quan sát, p50 / p95", percentiles(trace, 60)
    yield "Giá cho thực đơn một nhà hàng, p50 / p95", percentiles(menu, 300)
    yield (
        "Đọc một quan sát, p50 / p95",
        percentiles(lambda n: ledger.observation(f"syn-{n:07}"), 300),
    )
    yield "4 luồng đọc trong lúc 1 luồng ghi", mixed(ledger, importer, menu, count, seed)
    yield "Người ghi thứ hai chờ trong lúc nhập cả tập", second_writer(importer, count, seed)
    yield "Dung lượng file", f"{size_mb(path):.1f} MB"
    copies = folder / f"copies-{count}"
    spent = timed(lambda: back_up(path, copies))
    copy = next(copies.glob("*.sqlite3"))
    yield "Sao lưu, gồm kiểm tra", f"{spent:.2f} s"
    yield "Kiểm tra bản sao lưu", f"{timed(lambda: verify(copy)):.2f} s"
    target = folder / f"restored-{count}.sqlite3"
    spent = timed(lambda: restore(copy, target, replace=False, safety_folder=copies))
    yield "Khôi phục, gồm kiểm tra", f"{spent:.2f} s"
    yield "Bộ nhớ cao nhất của tiến trình", f"{peak_memory_mb():.0f} MB"


# The question a menu asks: the price of every ingredient of its dishes, if there is one.
MENU_PRICES = """
    SELECT d.id, i.ingredient_id, i.spec_id, p.price_per_kg
    FROM dishes AS d JOIN dish_ingredients AS i ON i.dish_id = d.id
    LEFT JOIN release_prices AS p ON p.release_id = ? AND p.spec_id = i.spec_id
    WHERE d.restaurant_id = ?
"""


def mixed(
    ledger: SqlitePriceLedger,
    importer: PriceImporter,
    read: Callable[[int], None],
    count: int,
    seed: int,
) -> str:
    """Twenty imports of 100 rows, one after another, while four threads keep reading."""
    done, failures, spent = threading.Event(), list[Exception](), list[float]()

    def reader(first: int) -> None:
        n = first
        while not done.is_set():
            try:
                spent.append(timed(lambda n=n: read(n)) * 1000)  # type: ignore[misc]
            except Exception as error:
                failures.append(error)
            n += 1

    threads = [threading.Thread(target=reader, args=(n * 7,)) for n in range(4)]
    for thread in threads:
        thread.start()
    try:
        writes = [
            timed(
                lambda n=n: importer.run(  # type: ignore[misc]
                    ImportBatch("more", observations=observations(100, seed + n, count + n * 100)),
                    "benchmark",
                )
            )
            * 1000
            for n in range(20)
        ]
    finally:
        done.set()
        for thread in threads:
            thread.join()
    assert sum(1 for _ in ledger.observations()) == count + 2000
    return (
        f"{len(failures)} lỗi; đọc p95 {sorted(spent)[int(len(spent) * 0.95) - 1]:.1f} ms; "
        f"ghi 100 dòng p50 {statistics.median(writes):.0f} ms"
    )


def second_writer(importer: PriceImporter, count: int, seed: int) -> str:
    """Ten rows, while a dry run of the whole batch holds the lock as a real import would."""
    large = ImportBatch("large", observations=observations(count, seed, count * 10))
    small = ImportBatch("small", observations=observations(10, seed, count * 20))
    first = threading.Thread(target=lambda: importer.run(large, "benchmark", dry_run=True))
    first.start()
    time.sleep(0.1)  # so that the other one has the lock
    spent = timed(lambda: importer.run(small, "benchmark"))
    first.join()
    return f"ghi được sau {spent:.1f} s"


def size_mb(path: Path) -> float:
    with closing(sqlite3.connect(path)) as connection:
        pages = connection.execute("PRAGMA page_count").fetchone()[0]
        return float(pages * connection.execute("PRAGMA page_size").fetchone()[0] / 1024**2)


def query_plans(path: Path) -> Iterator[str]:
    queries = {
        "một quy cách": ("SELECT * FROM price_observations WHERE spec_id = ? ORDER BY id", ("s",)),
        "dòng trùng": ("SELECT id FROM price_observations WHERE duplicate_key = ?", ("k",)),
        "thực đơn": (MENU_PRICES, ("r", "x")),
        "bằng chứng": ("SELECT * FROM release_evidence WHERE release_id = ?", ("r",)),
    }
    with closing(sqlite3.connect(path)) as connection:
        for name, (sql, values) in queries.items():
            steps = [row[3] for row in connection.execute(f"EXPLAIN QUERY PLAN {sql}", values)]
            yield f"- {name}: {'; '.join(steps)}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sizes", type=int, nargs="+", default=[10_000, 100_000])
    parser.add_argument("--seed", type=int, default=27)
    parser.add_argument("--plans", action="store_true", help="also print the query plans")
    options = parser.parse_args()
    print(
        f"Python {platform.python_version()}, SQLite {sqlite3.sqlite_version}, "
        f"{platform.system()} {platform.machine()}. Seed {options.seed}. "
        f"{DISHES} món, {RESTAURANTS} nhà hàng, {INGREDIENTS} nguyên liệu, {SPECS} quy cách, "
        f"{SHOPS} nơi bán. Dữ liệu giả lập.\n"
    )
    with tempfile.TemporaryDirectory() as folder:
        for count in options.sizes:
            print(f"| {count:,} quan sát | Đo được |\n| :--- | ---: |")
            for name, value in measure(count, options.seed, Path(folder)):
                print(f"| {name} | {value} |", flush=True)
            print()
        if options.plans:
            print("\n".join(query_plans(Path(folder) / f"{options.sizes[0]}.sqlite3")))


if __name__ == "__main__":
    main()
