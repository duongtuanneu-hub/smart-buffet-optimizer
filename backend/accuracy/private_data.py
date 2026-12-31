"""Moves the observed prices out of the public repository without losing any (D-84).

    python -m accuracy.private_data backup      copies the files and a ledger of them, then checks
    python -m accuracy.private_data verify      the same checks on a copy made before
    python -m accuracy.private_data benchmark   works the published figures out again from the copy
    python -m accuracy.private_data audit       where the repository still shows a price of a shop
    python -m accuracy.private_data public      writes what may stay public, to look at
    python -m accuracy.private_data restore     puts the files a folder lacks into it

The copy is a folder outside every repository, ~/.smart-buffet/accuracy-data unless --folder says
otherwise. Nothing here deletes a file, overwrites one that differs or touches the ledger in use.
The steps and the acceptance list: docs/accuracy/PUBLIC_PRICE_MIGRATION_PLAN.md.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from statistics import median
from typing import Any

from accuracy import input_data, price_set
from accuracy.data_files import (
    DATA,
    REFERENCE,
    ROOT,
    Pins,
    differences,
    is_linked,
    read_pins,
    sha256,
)
from accuracy.observations import PRICES_FILE, UNITS_PER_KG, number, web_host
from smart_buffet.modules.price_ledger import ledger_backup
from smart_buffet.modules.price_ledger.ledger_files import read_manifest
from smart_buffet.modules.price_ledger.models import Observation, ReleaseRules, Role
from smart_buffet.modules.price_ledger.price_import import PriceImporter
from smart_buffet.modules.price_ledger.price_releases import PriceReleases
from smart_buffet.modules.price_ledger.repository import SqlitePriceLedger
from smart_buffet.shared.errors import ConflictError, SmartBuffetError

SUMS, LEDGER = "SHA256SUMS", "ledger-backup"
V2 = f"{DATA}/v2"
RAW = {
    f"{V2}/{price_set.CALIBRATION}": Role.CALIBRATION,
    f"{V2}/{price_set.VERIFICATION}": Role.VERIFICATION,
}
FIRST_PRICES, PORTIONS = f"{DATA}/{PRICES_FILE}", f"{DATA}/portion_evidence.csv"
BUILT = f"{V2}/{price_set.REFERENCE}"
CATALOGUE = "backend/src/smart_buffet/data/demo_catalog.json"
DIGITS = 6  # sums of decimals differ in the last places between versions of Python

Row = Mapping[str, str]


@dataclass(frozen=True)
class Check:
    name: str
    problems: tuple[str, ...]
    detail: str = ""


def default_folder() -> Path:
    return Path.home() / ".smart-buffet" / "accuracy-data"


def rows_of(path: Path) -> list[Row]:
    with path.open(encoding="utf-8-sig", newline="") as file:
        return [
            {key: (cell or "").strip() for key, cell in row.items()} for row in csv.DictReader(file)
        ]


# -- Copies ------------------------------------------------------------------------------------


def refuse_git(folder: Path, names: Iterable[str]) -> None:
    """Observed prices are one `git add` away from being public in a repository (D-74). Looks at
    every single file: a folder on the way to it may be a link into one."""
    for name in ("x", *names):
        ledger_backup.refuse_repository(folder / name)


def copy_missing(source: Path, target: Path, files: Mapping[str, str]) -> list[str]:
    """Copies what `target` lacks. Refuses, before the first copy, a target in a repository and
    when either side holds anything but the originals. Returns the names of the files it wrote."""
    refuse_git(target, files)
    wrong = differences(source, files)
    if wrong:
        raise ConflictError("nơi chép đi không còn đúng bản gốc: " + "; ".join(wrong))
    there = {name: digest for name, digest in files.items() if os.path.lexists(target / name)}
    if wrong := differences(target, there):
        raise ConflictError("nơi chép tới có file khác bản gốc, không ghi đè: " + "; ".join(wrong))
    written = [name for name in files if name not in there]
    for name in written:
        _private_folder((target / name).parent)
        _write_new(target / name, (source / name).read_bytes(), files[name])
    return written


def _private_folder(path: Path) -> None:
    """`mkdir(parents=True)` would give the mode to the last folder only."""
    if not path.is_dir():
        _private_folder(path.parent)
        path.mkdir(mode=0o700, exist_ok=True)


def put_back(folder: Path, target: Path, pins: Pins) -> tuple[list[str], list[str]]:
    """The files written, and those `target` holds in another version, which are left alone."""
    refuse_git(target, pins.files)
    there = {name: digest for name, digest in pins.files.items() if os.path.lexists(target / name)}
    changed = [name for name, digest in there.items() if differences(target, {name: digest})]
    missing = {name: digest for name, digest in pins.files.items() if name not in there}
    return copy_missing(folder, target, missing), changed


def _write_new(path: Path, content: bytes, digest: str = "") -> None:
    """The file is there whole or not at all, also when the computer stops halfway. What is left
    of such an attempt has another name each time, so the next one is not held up by it."""
    handle, name = tempfile.mkstemp(".partial", f".{path.name}.", path.parent)  # mode 0600
    partial = Path(name)
    try:
        with os.fdopen(handle, "wb") as file:
            file.write(content)
            file.flush()
            os.fsync(file.fileno())
        if digest and sha256(partial) != digest:
            raise ConflictError(f"chép không đúng: {path.name}")
        os.link(partial, path)  # unlike a rename, never replaces a file that has just come
    finally:
        partial.unlink()


def _sums(files: Mapping[str, str]) -> str:
    """As `shasum -a 256 -c` reads it, so that the copy can be checked without this program."""
    return "".join(f"{digest}  {name}\n" for name, digest in sorted(files.items()))


def make_ledger(folder: Path, work: Path) -> Path:
    """A new ledger with every observation, apart from the one in use."""
    path = work / "ledger.sqlite3"
    refuse_git(work, [path.name])  # the folder for temporary files may be anywhere
    manifest = read_manifest(folder / DATA / "ledger/manifest.json")
    day = max((check.checked_date for check in manifest.checks), default="")
    today = max(day, *(row.observed_date for row in manifest.observations))
    report = PriceImporter(SqlitePriceLedger.create(path), lambda: today).run(manifest, "local")
    if report.errors:
        raise ConflictError(
            f"không nhập được: {report.errors[0].where}: {report.errors[0].message}"
        )
    return path


def back_up(folder: Path, pins: Pins, root: Path = ROOT) -> list[Check]:
    refuse_git(folder, (*pins.files, SUMS, f"{LEDGER}/x"))
    copy_missing(root, folder, pins.files)
    if not (folder / SUMS).exists():
        _write_new(folder / SUMS, _sums(pins.files).encode())
    if not list((folder / LEDGER).glob("*.sqlite3")):
        with tempfile.TemporaryDirectory() as work:
            ledger_backup.back_up(make_ledger(folder, Path(work)), folder / LEDGER)
    return verify(folder, pins)


def verify(folder: Path, pins: Pins) -> list[Check]:
    """The copy itself, and a trial of getting everything back from it. Changes nothing."""
    ledger_backup.refuse_repository(folder / "x")
    missing = differences(folder, pins.files)
    checks = [Check("File khớp SHA-256", tuple(missing), f"{len(pins.files)} file")]
    sums = folder / SUMS
    same = sums.is_file() and sums.read_text("utf-8") == _sums(pins.files)
    checks.append(Check(f"{SUMS} đúng", () if same else (f"thiếu hoặc khác {SUMS}",)))
    ledgers = [f"{LEDGER}/{path.name}" for path in (folder / LEDGER).glob("*")]
    linked = [name for name in (SUMS, LEDGER, *ledgers) if is_linked(folder, name)]
    checks.append(Check("Mọi thứ nằm thật trong thư mục, không phải liên kết", tuple(linked)))
    with tempfile.TemporaryDirectory() as work:
        trial = Path(work)
        problems = missing or _attempt(lambda: copy_missing(folder, trial / "files", pins.files))
        problems = problems or differences(trial / "files", pins.files)
        checks.append(Check("Khôi phục thử các file", tuple(problems), f"{len(pins.files)} file"))
        checks += _try_ledger(folder, trial, pins)
    return checks


def _attempt(work: Callable[[], object]) -> list[str]:
    try:
        work()
    except (SmartBuffetError, OSError) as error:
        return [str(error)]
    return []


def _try_ledger(folder: Path, trial: Path, pins: Pins) -> Iterator[Check]:
    copies = sorted((folder / LEDGER).glob("*.sqlite3"))
    if not copies:
        yield Check("Bản sao lưu sổ giá", ("không có",))
        return
    for copy in copies:
        found = ledger_backup.verify(copy)
        yield Check(
            f"Bản sao lưu sổ giá {copy.name}", found.problems, f"{found.observations} quan sát"
        )
    restored = trial / "restored.sqlite3"
    problems = _attempt(
        lambda: ledger_backup.restore(copies[-1], restored, replace=False, safety_folder=trial)
    )
    if problems or not all((folder / name).is_file() for name in RAW):
        yield Check("Khôi phục thử sổ giá", (*problems, "không đối chiếu được với CSV"))
        return
    stored = {row.id: row for row in SqlitePriceLedger.open(restored).observations()}
    wrong, compared = compare_observations(folder, stored)
    if compared != pins.observations:
        wrong.append(f"đối chiếu {compared} quan sát, cần {pins.observations}")
    yield Check(
        "Sổ đã khôi phục khớp từng ô của CSV",
        tuple(wrong),
        f"{compared}/{pins.observations} quan sát",
    )


TEXTS = {
    "seller_group": "source_id",
    "status": "status",
    "product_name": "product_name",
    "form": "form",
    "size_unit": "size_unit",
    "species": "species",
    "commercial_grade": "grade",
    "city": "area",
    "price_quote": "price_quote",
    "unit": "unit",
    "in_stock": "in_stock",
    "price_type": "price_type",
    "source_url": "source_url",
    "source_date": "posted_date",
    "read_date": "observed_date",
    "read_method": "read_method",
    "comment": "comment",
}
NUMBERS = {
    "size_low": "size_low",
    "size_high": "size_high",
    "price_vnd": "price",
    "quantity": "quantity",
    "piece_g_low": "piece_g_low",
    "piece_g_high": "piece_g_high",
}
ANSWERS = {
    "type_ok": "matches_spec",
    "unit_explicit": "unit_explicit",
    "several_prices_unclear": "several_prices_unclear",
    "promo": "promo",
}


def compare_observations(folder: Path, stored: Mapping[str, Observation]) -> tuple[list[str], int]:
    """Every cell of the CSV files against the ledger, read here without the importer. Also the
    number of rows compared. A message names the cell, never the price."""
    ledger = folder / DATA / "ledger"
    specs = {row["spec_id"]: row["ingredient_id"] for row in rows_of(ledger / "specs.csv")}
    others = {row["code"]: row["ingredient_id"] for row in rows_of(ledger / "codes.csv")}
    wrong, names = [], []
    for name, role in RAW.items():
        for row in rows_of(folder / name):
            key = row["observation_id"]
            names.append(key)
            if (found := stored.get(key)) is None:
                wrong.append(f"{key}: không có trong sổ")
                continue
            code = row["ingredient_id"]
            expected: dict[str, object] = {"role": role, "spec_id": code if code in specs else None}
            expected |= {"ingredient_id": specs.get(code) or others.get(code), "currency": "VND"}
            expected |= {there: row[here] for here, there in TEXTS.items()}
            expected |= {there: number(row[here]) for here, there in NUMBERS.items()}
            expected |= {there: row[here] == "yes" for here, there in ANSWERS.items()}
            wrong += [
                f"{key}: khác ở {field}"
                for field, value in expected.items()
                if getattr(found, field) != value
            ]
    wrong += [f"{key}: có hai dòng trong CSV" for key, n in Counter(names).items() if n > 1]
    wrong += [f"{key}: có trong sổ, không có trong CSV" for key in sorted(set(stored) - set(names))]
    return wrong, len(names)


# -- The published figures ---------------------------------------------------------------------


def _rounded(value: Any) -> Any:
    if isinstance(value, float):
        return float(f"{value:.{DIGITS}g}")
    if isinstance(value, Mapping):
        return {str(key): _rounded(part) for key, part in value.items()}
    if isinstance(value, list | tuple):
        return [_rounded(part) for part in value]
    return value


def benchmark(folder: Path) -> dict[str, Any]:
    """The parts of the benchmark that read observed prices. `digest` covers every figure, also
    those of single shops, which are not to be published."""
    data, v2 = folder / DATA, folder / V2
    built = price_set.as_csv(price_set.build(price_set.load(v2, verification=False)))
    compared = price_set.compare(v2)
    prices = input_data.measure_prices(data, folder / REFERENCE)
    shares = input_data.measure_yields(data, folder / REFERENCE)
    whole = _rounded({"compare": compared, "prices": prices, "shares": shares})
    text = json.dumps(whole, ensure_ascii=False, sort_keys=True)

    def short(found: Mapping[str, Any]) -> dict[str, Any]:
        keys = "status", "mae", "wape", "bias", "n_dishes", "n_independent_sources"
        return {key: found[key] for key in keys if key in found}

    main = compared["main"]
    with tempfile.TemporaryDirectory() as work:
        ledger = SqlitePriceLedger.open(make_ledger(folder, Path(work)))
        # The rules of the V2 protocol, in the terms of the ledger: a simulation, not a release.
        rules = ReleaseRules(
            as_of=max(row.observed_date for row in ledger.observations()),
            assumed_owners=True,
            assumed_findings=("not_found", "silent"),
            with_promo=True,
        )
        release = PriceReleases(ledger, lambda: rules.as_of).compute(rules)
    from_ledger = {
        price.spec_id: tuple(
            str(value or "") for value in (price.price_per_kg, price.low, price.high)
        )
        for price in release.prices
    }
    published = {
        row["ingredient_id"]: (row["price_per_kg"], row["low"], row["high"])
        for row in rows_of(folder / BUILT)
    }
    return {
        "ledger_gives_v2": from_ledger == published,
        "digest": hashlib.sha256(text.encode()).hexdigest(),
        "v2_is_what_the_rows_give": built == (folder / BUILT).read_text("utf-8"),
        "rows": _rounded({k: compared["rows"][k] for k in ("verification", "counted")}),
        "v1": _rounded(short(main["v1"])),
        "v2": _rounded(short(main["v2"])),
        "ranges_95_all_sources": _rounded(compared["ranges_95_all_sources"]),
        "verdicts_changed": {
            name: f"{found['changed']}/{found['situations']}"
            for name, found in compared["verdicts"].items()
        },
        "first_prices": _rounded(short(prices["overall"])),
        "first_shares": _rounded(short(shares["overall"])),
    }


def check_benchmark(folder: Path, pins: Pins) -> tuple[list[Check], dict[str, Any]]:
    wrong = differences(folder, pins.inputs)
    checks = [Check("Dữ liệu đầu vào là bản gốc", tuple(wrong), f"{len(pins.inputs)} file")]
    if any(problem.startswith("thiếu") for problem in wrong):
        return checks, {}
    found = benchmark(folder)
    for key, expected in pins.results.items():
        same = found.get(key) == expected
        checks.append(Check(f"Kết quả {key}", () if same else (f"ra {found.get(key)}",)))
    return checks, found


# -- What the repository shows -----------------------------------------------------------------


def public_files(folder: Path) -> dict[str, str]:
    """What stays of the files that mix prices with descriptions. No price at all, not even the
    median of many shops: none of the sources has given its permission (D-86)."""
    kept = [
        "version",
        "ingredient_id",
        "dish_id",
        "dish_name",
        "precooked",
        "dish_kind_known",
        "specification",
        "states",
        "evidence",
        "sellers",
        "observations",
        "read_from",
        "read_to",
    ]
    built = [{key: row[key] for key in kept} for row in rows_of(folder / BUILT)]
    shops: dict[str, set[str]] = defaultdict(set)
    for row in rows_of(folder / FIRST_PRICES):
        if row["collection"] == "calibration":  # what the table was made from
            shops[row["ingredient_id"]].add(row["seller_group"])
    table = []
    for row in rows_of(folder / REFERENCE):
        sellers = shops.get(row["ingredient_id"], set())
        table.append(
            {
                **{key: row[key] for key in ("ingredient_id", "ingredient_name", "category")},
                "sellers": str(len(sellers)) if sellers else "không rõ",
                **{key: row[key] for key in ("edible_ratio", "edible_ratio_source")},
            }
        )
    public = {BUILT: price_set.as_csv(built), REFERENCE: price_set.as_csv(table)}
    if (folder / PORTIONS).is_file():
        hosts = _shops(folder)[1]
        rows = [r for r in rows_of(folder / PORTIONS) if web_host(r["source_url"]) not in hosts]
        public[PORTIONS] = price_set.as_csv(rows)
    return public


def _shops(folder: Path) -> tuple[set[str], set[str]]:
    """The names and sites of every shop with a price in the files."""
    names, hosts = set[str](), set[str]()
    for name in (*RAW, FIRST_PRICES):
        for row in rows_of(folder / name):
            names |= {row["seller_group"], row.get("seller", "")}
            hosts.add(web_host(row["source_url"]) or "")
    for row in rows_of(folder / REFERENCE):
        hosts |= {web_host(row.get(key, "")) or "" for key in ("source_url", "source_url_2")}
    return {name.casefold() for name in names if len(name) > 4}, hosts - {""}


def _prices(folder: Path) -> set[int]:
    """Every price that must not be public: of one shop, as printed and per kilogram, and what was
    worked out from several (D-86), as it is and to the thousand."""
    found = _middles(folder)
    for name in (*RAW, FIRST_PRICES):
        for row in rows_of(folder / name):
            price, quantity = number(row["price_vnd"]), number(row["quantity"])
            found |= {price or 0, number(row.get("price_per_kg", "")) or 0}
            if price and quantity and (factor := UNITS_PER_KG.get(row["unit"])):
                found.add(price / quantity * factor)
    for row in rows_of(folder / REFERENCE):
        keys = "price_low", "price_high", "reference_price", "price_per_kg"
        found |= {number(row[key]) or 0 for key in keys}
        found |= {float(text) for text in re.findall(r"\b\d{5,7}\b", row["assumptions"])}
    return {round(price) for price in found if price >= 10_000}


def _middles(folder: Path) -> set[float]:
    found = set[float]()
    for row in rows_of(folder / BUILT):
        found |= {number(row[key]) or 0 for key in ("price_per_kg", "low", "high")}
    data = price_set.load(folder / V2)
    for rows in (data.calibration, data.verification):
        for sellers in price_set.by_seller(filter(data.passes, rows)).values():
            found |= {*sellers.values(), median(sellers.values())}
    first = input_data.measure_prices(folder / DATA, folder / REFERENCE)
    found |= {dish["observed"] for dish in first["dishes"]}
    return found | {round(price, -3) for price in found}


def _numbers(value: Any) -> Iterator[float]:
    if isinstance(value, dict):
        value = list(value.values())
    if isinstance(value, list):
        for part in value:
            yield from _numbers(part)
    elif isinstance(value, int | float):
        yield value


# Each is looked for on its own: of "2 450 000" nobody can tell whether it is one number or two.
WHOLE = (
    re.compile(r"(?<![\d.])(?<!\d,)\d{1,3}(?:[.,]\d{3})+(?!\d)"),  # 450.000, 450,000
    re.compile(r"(?<![\d.])\d{5,7}(?!\d)"),  # also right after the comma of a CSV file
    re.compile(r"(?<![\d.,])(?=(\d{1,3}(?:[ \u00a0\u202f_]\d{3})+)(?!\d))"),  # 450 000
)
THOUSANDS = re.compile(r"(?<![\d.,])(\d{2,4})\s?(?:k|nghìn|ngàn)\b", re.IGNORECASE)
MILLIONS = re.compile(r"(?<![\d.,])(\d{1,2}(?:[.,]\d{1,3})?)\s?(?:tr|triệu)\b", re.IGNORECASE)


def _amounts(line: str, table: bool) -> set[int]:
    if table:  # its commas are no thousands separators
        line = " | ".join(next(csv.reader([line]), []))
    texts = [found[found.re.groups] for pattern in WHOLE for found in pattern.finditer(line)]
    whole = {int(re.sub(r"\D", "", text)) for text in texts}
    thousands = {int(found[1]) * 1000 for found in THOUSANDS.finditer(line)}
    millions = {
        round(float(found[1].replace(",", ".")) * 1_000_000) for found in MILLIONS.finditer(line)
    }
    return whole | thousands | millions


@dataclass(frozen=True)
class Trace:
    """How much of the observed prices one file shows. Lines, not prices, so it can be printed."""

    shops: int
    prices: int
    lines: tuple[int, ...]

    @property
    def matters(self) -> bool:
        """A price beside the name of a shop, or many prices that are not round. A round amount
        alone proves nothing: a ticket or an invented price of a test looks the same."""
        return bool(self.shops and self.lines) or self.prices >= 3


def traces(texts: Iterable[tuple[str, str]], folder: Path, catalogue: Any) -> dict[str, Trace]:
    """Every file with an amount that is also an observed price. `catalogue` is that of the app: it
    keeps its prices for now (D-79), so they do not count."""
    names, hosts = _shops(folder)
    kept = {round(value) for value in _numbers(catalogue)}
    prices, found = _prices(folder) - kept, {}
    for path, text in texts:
        lowered = text.casefold()
        shops = sum(name in lowered for name in names | hosts)
        lines, odd = [], set[int]()
        for line, content in enumerate(text.splitlines(), 1):
            if amounts := _amounts(content, path.endswith(".csv")) & prices:
                lines.append(line)
                odd |= {amount for amount in amounts if amount % 10_000}
        if lines:
            found[path] = Trace(shops, len(odd), tuple(lines))
    return found


def tracked_texts(root: Path) -> Iterator[tuple[str, str]]:
    command = ["git", "-C", str(root), "ls-files", "-z"]
    listed = subprocess.run(command, capture_output=True, check=True, text=True).stdout  # noqa: S603
    for name in filter(None, listed.split("\0")):
        try:
            yield name, (root / name).read_text("utf-8")
        except (OSError, UnicodeDecodeError):  # an image, or a file deleted but not committed
            continue


def audit(folder: Path, pins: Pins, root: Path = ROOT) -> tuple[list[str], dict[str, int]]:
    """Lines to print, and how many files are still to be cleaned, wait for a person to read them,
    or are known to nobody. It finds amounts, not a sentence from which one can be worked out."""
    catalogue = json.loads((root / CATALOGUE).read_text("utf-8"))
    found = traces(tracked_texts(root), folder, catalogue)
    public = public_files(folder)
    steps = {
        **dict.fromkeys(pins.removed, "GỠ"),
        **dict.fromkeys(pins.summarised, "THAY BẰNG BẢN TỔNG HỢP"),
        **dict.fromkeys(pins.edited, "BỎ GIÁ ĐƠN LẺ"),
    }
    lines, count = [], Counter[str](to_clean=0, to_check=0, unknown=0)

    def where(name: str) -> str:
        return ", ".join(map(str, found[name].lines[:20])) if name in found else ""

    def read_by_a_person(name: str) -> bool:
        allowed = pins.stays[name]["lines"] if name in pins.stays else 0
        return name not in found or len(found[name].lines) <= allowed

    for name, step in steps.items():
        path = root / name
        if not path.is_file():
            lines.append(f"  đã gỡ: {name}")
        elif sha256(path) == pins.files[name]:
            count["to_clean"] += 1
            lines.append(f"  {step}: {name}")
        elif name in pins.removed:
            count["unknown"] += 1
            lines.append(f"  CÒN MỘT BẢN KHÁC BẢN GỐC: {name}")
        elif name in pins.summarised:
            if path.read_text("utf-8") == public.get(name):
                lines.append(f"  đã thay bằng bản tổng hợp: {name}")
            else:
                count["to_check"] += 1
                lines.append(f"  KHÁC CẢ BẢN GỐC LẪN BẢN CỦA LỆNH public: {name}")
        elif read_by_a_person(name):
            lines.append(f"  đã sửa: {name}")
        else:
            count["to_check"] += 1
            lines.append(f"  ĐÃ SỬA NHƯNG CÒN SỐ TRÙNG GIÁ, dòng {where(name)}: {name}")
    for name, trace in found.items():
        if name not in steps and name not in pins.stays and trace.matters:
            count["unknown"] += 1
            lines.append(f"  CHƯA CÓ TRONG KẾ HOẠCH: {name}, dòng {where(name)}")
    weak = [n for n in found if n not in steps and n not in pins.stays and not found[n].matters]
    if weak:
        lines.append("  chỉ có số tròn, không nêu nơi bán, thường là trùng ngẫu nhiên:")
        lines += [f"    {name}, dòng {where(name)}" for name in weak]
    for name, kept in pins.stays.items():
        if name in steps:
            continue
        if read_by_a_person(name):
            lines.append(f"  giữ: {name} ({kept['why']})")
        else:
            count["to_check"] += 1
            lines.append(f"  NHIỀU DÒNG TRÙNG GIÁ HƠN LÚC ĐÃ XEM, dòng {where(name)}: {name}")
    return lines, dict(count)


# -- Command line ------------------------------------------------------------------------------


def _print(checks: Iterable[Check]) -> int:
    failed = 0
    for check in checks:
        failed += bool(check.problems)
        detail = f" ({check.detail})" if check.detail else ""
        print(f"{'FAIL' if check.problems else 'PASS'}  {check.name}{detail}")
        for problem in check.problems[:10]:
            print(f"      - {problem}")
    print("\nKẾT LUẬN: " + (f"FAIL, {failed} mục." if failed else "PASS."))
    return 1 if failed else 0


def main(arguments: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sao lưu và kiểm tra dữ liệu giá thô (D-84).")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, text in (
        ("backup", "chép ra ngoài repo rồi kiểm tra; không ghi đè gì"),
        ("verify", "kiểm tra bản đã chép, khôi phục thử, đối chiếu từng quan sát"),
        ("benchmark", "tính lại các số đã công bố từ bản đã chép"),
        ("audit", "repo còn để lộ giá của nơi bán ở đâu"),
        ("public", "viết bản được phép công khai ra một thư mục để xem"),
        ("restore", "chép lại những file một thư mục đang thiếu"),
    ):
        command = commands.add_parser(name, help=text, description=text)
        command.add_argument(
            "--folder", type=Path, default=default_folder(), help="nơi giữ bản sao"
        )
        if name == "public":
            command.add_argument("--to", type=Path, required=True, help="thư mục mới, ngoài repo")
        if name == "restore":
            command.add_argument("--to", type=Path, required=True, help="thư mục nhận, ngoài repo")
    options = parser.parse_args(arguments)
    folder, pins = options.folder.expanduser(), read_pins()
    try:
        if options.command == "backup":
            print(f"Bản sao: {folder}\n")
            return _print(back_up(folder, pins))
        if options.command == "verify":
            return _print(verify(folder, pins))
        if options.command == "benchmark":
            checks, found = check_benchmark(folder, pins)
            print(json.dumps(found, ensure_ascii=False, indent=2) + "\n")
            return _print(checks)
        if options.command == "audit":
            lines, count = audit(folder, pins)
            print("\n".join(lines))
            print(f"\nCòn phải gỡ hoặc sửa: {count['to_clean']}.")
            print(f"Cần người xem lại: {count['to_check']}. Chưa có kế hoạch: {count['unknown']}.")
            return 1 if count["to_check"] or count["unknown"] else 0
        if options.command == "public":
            public = public_files(folder)
            refuse_git(options.to.expanduser(), public)
            for name, text in public.items():
                path = options.to.expanduser() / name
                path.parent.mkdir(parents=True, exist_ok=True)
                _write_new(path, text.encode())
                print(f"Đã viết {path}")
            return 0
        written, changed = put_back(folder, options.to.expanduser(), pins)
        print("\n".join(f"Đã chép lại {name}" for name in written) or "Không thiếu file nào.")
        for name in changed:
            print(f"Khác bản gốc, giữ nguyên: {name}.")
    except (SmartBuffetError, OSError, price_set.DataError) as error:
        print(f"LỖI: {error}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
