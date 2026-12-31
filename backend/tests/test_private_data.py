"""Moving the observed prices out of the repository, and the made-up ones that take their place."""

import contextlib
import csv
import io
import json
import shutil
import tempfile
import unittest
from collections import Counter, defaultdict
from dataclasses import replace
from pathlib import Path
from statistics import fmean, median, median_high, median_low
from unittest import mock

from accuracy import data_files, input_data, price_set, private_data, run, synthetic
from accuracy.data_files import DATA, MADE_UP, REFERENCE, Pins, read_pins, sha256
from smart_buffet.modules.price_ledger.repository import SqlitePriceLedger
from smart_buffet.shared.errors import ConflictError
from tests import MADE_UP as FOLDER
from tests import TRUTH

DOCUMENT = "docs/ghi-chu.md"
CALIBRATION, VERIFICATION = private_data.RAW

# Why the original rows were left out, on 2026-12-28. The made-up rows must know all of these.
REASONS_OF_THE_ORIGINAL = {
    "quyền dữ liệu",
    "R1 không đọc được giá trên trang",
    "R2 đơn vị không ghi rõ",
    "R4 nhiều giá không rõ quy cách",
    "R5 khác cỡ",
    "R5 khác dạng hàng",
    "R5 khác loài",
    "R5 khác loại",
    "R5 không ghi cỡ",
    "R5 không ghi dạng hàng",
    "R5 không rõ loài",
    "R5 mực ống không rõ cỡ",
    "R5 nguyên liệu ngoài phạm vi",
}


class MadeUpData(unittest.TestCase):
    """It has a known answer, and whoever forgets a rule gets another one."""

    def test_v2_is_the_known_answer(self):
        built = {r["ingredient_id"]: r for r in price_set.build(price_set.load())}
        self.assertEqual(TRUTH.v2, {i: r["price_per_kg"] for i, r in built.items() if r["sellers"]})
        self.assertEqual(TRUTH.sellers, {i: r["sellers"] for i, r in built.items()})
        self.assertEqual(
            {"NONE", "SINGLE", "WEAK", "SUPPORTED"}, {r["evidence"] for r in built.values()}
        )

    def test_the_error_of_v2_is_the_known_one(self):
        with mock.patch.object(price_set, "verdict_changes", lambda *_, **__: {}):
            found = price_set.compare()["main"]["v2"]
        both = TRUTH.v2.keys() & TRUTH.observed.keys()
        errors = [TRUTH.v2[i] - TRUTH.observed[i] for i in both]
        total = sum(TRUTH.observed[i] for i in both)
        self.assertGreater(len(both), 10)
        self.assertAlmostEqual(found["mae"], fmean(map(abs, errors)))
        self.assertAlmostEqual(found["wape"], sum(map(abs, errors)) / total)
        self.assertAlmostEqual(found["bias"], sum(errors) / total)
        self.assertNotAlmostEqual(found["wape"], abs(found["bias"]))
        self.assertTrue(TRUTH.observed.keys() - TRUTH.v2.keys())
        self.assertTrue(TRUTH.v2.keys() - TRUTH.observed.keys())

    def test_the_first_collection_gives_the_known_answers(self):
        for result, truth in (
            (input_data.measure_prices(), TRUTH.holdout_prices),
            (input_data.measure_yields(), TRUTH.holdout_shares),
        ):
            seen = {dish["id"]: dish["observed"] for dish in result["dishes"]}
            self.assertEqual(truth.keys(), seen.keys())
            for name, value in truth.items():
                self.assertAlmostEqual(value, seen[name], places=4)
            self.assertEqual("measured", result["overall"]["status"])

    def test_every_reason_of_the_original_rows_occurs_in_both_sets(self):
        data = price_set.load()
        for rows in (data.calibration, data.verification):
            self.assertLessEqual(REASONS_OF_THE_ORIGINAL, {data.reason(row) for row in rows})

    def test_forgetting_any_rule_changes_a_price(self):
        data = price_set.load()
        for rows, truth in (
            (data.calibration, TRUTH.v2),
            (data.verification, TRUTH.observed),
        ):
            reasons = {data.reason(row) for row in rows if row["ingredient_id"] in price_set.SPECS}
            for reason in reasons - {None}:
                with self.subTest(reason):
                    sellers = price_set.by_seller(row for row in rows if data.passes(row, {reason}))
                    prices = {i: median(s.values()) for i, s in sellers.items()}
                    self.assertNotEqual(truth, prices)

    def test_other_arithmetic_is_not_accepted(self):
        """The expected file does not come from the program, so `check` sees a wrong sum."""

        def low_edge(row, unit):
            return price_set.number(row["size_low"]) if row["size_unit"] == unit else None

        for change in ({"median": fmean}, {"size_in": low_edge}, {"round": lambda x, _=0: int(x)}):
            with (
                self.subTest([*change]),
                mock.patch.multiple(price_set, create=True, **change),
                contextlib.redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(1, price_set.main(["check"]))
        with mock.patch.object(input_data, "median", fmean):
            seen = {d["id"]: d["observed"] for d in input_data.measure_prices()["dishes"]}
            self.assertNotEqual(TRUTH.holdout_prices, {k: round(v) for k, v in seen.items()})

    def test_every_harmless_value_occurs_in_rows_that_count(self):
        """Whoever refuses one of these loses a row, and `check` or the ledger tests say so."""
        data = price_set.load()
        for rows in (data.calibration, data.verification):
            counted = [row for row in rows if data.passes(row)]
            for column, values in synthetic.FINE.items():
                self.assertEqual({*values}, {row[column] for row in counted}, column)
            forms = {row["form"] for row in counted}
            self.assertEqual(set().union(*(s.forms for s in price_set.SPECS.values())), forms)
        self.assertEqual(
            price_set.READABLE, {*synthetic.FINE["status"]}, "a new status needs made-up rows"
        )

    def test_a_size_nobody_asked_for_is_harmless(self):
        """In both sets, in both units: the original rows had many of these."""
        data = price_set.load()
        for rows in (data.calibration, data.verification):
            units = {
                row["size_unit"]
                for row in filter(data.passes, rows)
                if row["size_low"] and not price_set.SPECS[row["ingredient_id"]].low
            }
            self.assertEqual({"con_per_kg", "g_each"}, units)

    def test_the_rows_that_count_have_all_the_original_ones_had(self):
        """Read off the original rows on 2026-12-29, without a price or a shop. A program that
        refuses one of these was found out by the original rows, so it must be by these."""
        data = price_set.load()
        for name, rows, no_prices in (
            # Among those without a price are none that the original rows gave one.
            ("calibration", data.calibration, {"VEG02", "DES02"}),
            ("verification", data.verification, {"SEA04", "SEA11", "STA02"}),
        ):
            counted = [row for row in rows if data.passes(row)]
            specs = price_set.SPECS
            allowed = {(i, form) for i in specs.keys() - no_prices for form in specs[i].forms}
            self.assertEqual(allowed, {(r["ingredient_id"], r["form"]) for r in counted}, name)
            kinds = {r["species"] for r in counted if not specs[r["ingredient_id"]].species}
            self.assertLessEqual({"", *synthetic.KINDS}, kinds)
            weights = {(r["quantity"], r["unit"]) for r in counted}
            self.assertLessEqual({*synthetic.WEIGHTS, ("1", "kg"), ("500", "g")}, weights)
            shops = Counter((r["ingredient_id"], r["seller_group"]) for r in counted)
            self.assertLessEqual({1, 2, 3, 4}, {*shops.values()})
            goods = Counter(shop for _, shop in shops)
            self.assertLess(min(goods.values()), 2)
            self.assertEqual({1, 2, 3, 4, 5}, {*Counter(i for i, _ in shops).values()})
            for property_, has in (
                ("a posted date", lambda r: r["source_date"]),
                ("the weight of a piece", lambda r: r["piece_g_low"]),
                ("a price in words", lambda r: not r["price_quote"].isdigit()),
                ("cheap goods", lambda r: price_set.price_per_kg(r) < 50_000),
                ("a small amount", lambda r: float(r["price_vnd"]) < 10_000),
            ):
                self.assertEqual({True, False}, {bool(has(r)) for r in counted}, property_)

    def test_every_price_has_all_of_it(self):
        """Not only the files as a whole: a mistake may concern a single specification."""
        data = price_set.load()
        for rows in (data.calibration, data.verification):
            counted = defaultdict(list)
            for row in filter(data.passes, rows):
                counted[row["ingredient_id"]].append(row)
            for name, own in counted.items():
                spec = price_set.SPECS[name]
                expected = {**synthetic.FINE, "promo": ("yes", "no"), "form": spec.forms}
                expected["species"] = [spec.species] if spec.species else ["", *synthetic.KINDS]
                with self.subTest(name):
                    for column, values in expected.items():
                        self.assertEqual({*values}, {row[column] for row in own}, column)
                    weights = {(row["quantity"], row["unit"]) for row in own}
                    self.assertLessEqual({*synthetic.WEIGHTS}, weights)
                    sizes = {price_set.size_in(row, spec.unit) for row in own}
                    if spec.low:
                        self.assertLessEqual({spec.low, spec.high}, sizes)
                        inside = [
                            r
                            for r in own
                            if spec.low < float(r["size_low"]) < float(r["size_high"])
                        ]
                        self.assertTrue([r for r in inside if float(r["size_high"]) < spec.high])
                    else:
                        units = {row["size_unit"] for row in own}
                        self.assertEqual({"", "con_per_kg", "g_each"}, units)
                    for has in (
                        lambda r: r["source_date"],
                        lambda r: r["piece_g_low"],
                        lambda r: r["comment"],
                        lambda r: r["price_quote"].isdigit(),
                        lambda r: len(r["product_name"]) > 40,
                        lambda r: "," in r["product_name"] and "(" in r["product_name"],
                    ):
                        self.assertEqual({True, False}, {bool(has(row)) for row in own})

    def test_every_reason_occurs_in_rows_of_every_kind(self):
        """So that a rule may not be skipped for some rows, such as those read before."""
        data = price_set.load()
        for rows in (data.calibration, data.verification):
            seen = defaultdict(set)
            for row in rows:
                reasons = [*price_set.broken_rules(row, data.usable.__contains__)]
                if len(reasons) == 1 and row["ingredient_id"] in price_set.SPECS:
                    for column in (*synthetic.FINE, "promo", "unit"):
                        seen[row["ingredient_id"], reasons[0], column].add(row[column])
            expected = {**synthetic.FINE, "promo": ("yes", "no"), "unit": ("g", "kg")}
            self.assertGreater(len(seen), 1000)
            for (name, reason, column), values in seen.items():
                self.assertLessEqual({*expected[column]}, values, (name, reason, column))

    def test_skipping_the_rules_for_some_rows_is_not_accepted(self):
        rules = price_set.broken_rules
        for column, value in (
            ("status", "match"),
            ("in_stock", "unknown"),
            ("promo", "yes"),
            ("read_method", "ai_reader"),
            ("unit", "g"),
        ):
            for start in ("R3", "R4", "R5 khác loại", "R5 khác loài", "R5 khác dạng", "R5 khác cỡ"):

                def laxer(row, usable, column=column, value=value, start=start):
                    for reason in rules(row, usable):
                        if row[column] != value or not reason.startswith(start):
                            yield reason

                with (
                    self.subTest(f"{column}={value}: {start}"),
                    mock.patch.object(price_set, "broken_rules", laxer),
                    contextlib.redirect_stdout(io.StringIO()),
                ):
                    self.assertEqual(1, price_set.main(["check"]))

    def test_two_middle_prices_of_a_shop_are_averaged(self):
        for other in (median_low, median_high, fmean):

            def by_seller(rows, other=other):
                found = defaultdict(lambda: defaultdict(list))
                for row in rows:
                    price = price_set.price_per_kg(row)
                    found[row["ingredient_id"]][row["seller_group"]].append(price)
                return {i: {s: other(p) for s, p in shops.items()} for i, shops in found.items()}

            with (
                self.subTest(other.__name__),
                mock.patch.object(price_set, "by_seller", by_seller),
                contextlib.redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(1, price_set.main(["check"]))

    def test_refusing_a_harmless_row_is_not_accepted(self):
        rules = price_set.broken_rules
        for name, refuses in (
            ("size", lambda r: r["size_low"] and not price_set.SPECS[r["ingredient_id"]].low),
            ("quantity", lambda r: r["quantity"] not in ("1", "500")),
            ("fraction", lambda r: "." in r["quantity"]),
            ("light pack", lambda r: r["unit"] == "g" and float(r["quantity"] or 0) < 250),
            ("odd pack", lambda r: r["unit"] == "g" and r["quantity"] not in ("250", "500")),
            ("kind", lambda r: r["species"] == "UNKNOWN"),
            ("cheap", lambda r: (price_set.price_per_kg(r) or 50_000) < 50_000),
            ("small amount", lambda r: float(r["price_vnd"] or 10_000) < 10_000),
            ("posted date", lambda r: r["source_date"]),
            ("piece", lambda r: r["piece_g_low"]),
            ("words", lambda r: not r["price_quote"].isdigit()),
            ("large squid", lambda r: r["ingredient_id"] == "SEA07L" and r["form"] == "frozen"),
            ("cut fish", lambda r: r["ingredient_id"] == "FIS03"),
            ("wings", lambda r: r["ingredient_id"] == "MEA06" and r["form"] == "unspecified"),
            ("cut fish match", lambda r: r["ingredient_id"] == "FIS03" and r["status"] == "match"),
            ("crab promo", lambda r: r["ingredient_id"] == "SEA05" and r["promo"] == "yes"),
            ("clam 1 kg", lambda r: r["ingredient_id"] == "SEA11" and r["quantity"] == "1"),
            ("long name", lambda r: len(r["product_name"]) > 40),
            ("punctuation", lambda r: set(r["product_name"]) & set(',()"')),
        ):

            def stricter(row, usable, refuses=refuses):
                yield from rules(row, usable)
                if row["ingredient_id"] in price_set.SPECS and refuses(row):
                    yield "quá chặt"

            with (
                self.subTest(name),
                mock.patch.object(price_set, "broken_rules", stricter),
                contextlib.redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(1, price_set.main(["check"]))

    def test_wrong_labels_are_not_accepted(self):
        for name, value in (
            ("EVIDENCE", {0: "NONE", 1: "WEAK", 2: "SINGLE"}),
            ("STATES", {**price_set.STATES, "cut": "song"}),
            ("KIND_UNKNOWN", frozenset()),
            ("READABLE", price_set.READABLE - {"match"}),
            ("VERSION", "v9"),
            ("SPECS", {n: replace(s, label="khác") for n, s in price_set.SPECS.items()}),
            ("demo_dishes", lambda: [replace(d, name="khác") for d in input_data.demo_dishes()]),
            ("DISH_OF", {**price_set.DISH_OF, "SEA01": ("ghe", False)}),
        ):
            with (
                self.subTest(name),
                mock.patch.object(price_set, name, value),
                contextlib.redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(1, price_set.main(["check"]))

    def test_some_sizes_lie_exactly_on_an_edge(self):
        data = price_set.load()
        for rows in (data.calibration, data.verification):
            edges = set()
            for row in filter(data.passes, rows):
                spec = price_set.SPECS[row["ingredient_id"]]
                size = price_set.size_in(row, spec.unit) if spec.low else None
                edges |= {size == spec.low and "low", size == spec.high and "high"}
            self.assertLessEqual({"low", "high"}, edges)

    def test_forgetting_any_rule_of_the_first_collection_changes_a_figure(self):
        for patched, change, measure in (
            (input_data, {"is_counted": lambda row: True}, input_data.measure_prices),
            (input_data, {"is_counted": lambda row: True}, input_data.measure_yields),
            (input_data, {"why_not": lambda target, row: None}, input_data.measure_prices),
            (input_data, {"why_not": lambda target, row: None}, input_data.measure_yields),
            (input_data, {"sites_by_ingredient": lambda path: {}}, input_data.measure_prices),
            (input_data, {"sites_by_ingredient": lambda path: {}}, input_data.measure_yields),
        ):
            before = measure()["overall"]
            with self.subTest([*change, measure.__name__]), mock.patch.multiple(patched, **change):
                self.assertNotEqual(before, measure()["overall"])

    def test_no_real_shop_is_named(self):
        for name in (*private_data.RAW, private_data.FIRST_PRICES, REFERENCE):
            for row in private_data.rows_of(FOLDER / name):
                self.assertTrue(row["source_url"].startswith("https://"))
                own = row["source_url"] in {
                    p.source_url
                    for dish in input_data.demo_dishes()
                    for p in (dish.price, dish.precooked_price)
                    if p
                }  # the page the app names for its own sample price
                self.assertTrue(own or ".example.vn/" in row["source_url"], row)

    def test_only_an_empty_folder_is_filled(self):
        with self.assertRaises(FileExistsError):
            synthetic.write(FOLDER)


class Origin(unittest.TestCase):
    """Nobody may take figures from made-up or altered files for accuracy."""

    def test_made_up_data_says_so(self):
        self.assertIn("GIẢ LẬP", data_files.origin(FOLDER / DATA))
        self.assertIn("GIẢ LẬP", data_files.origin(FOLDER / DATA / "v2"))
        with contextlib.redirect_stdout(io.StringIO()) as printed:
            self.assertEqual(0, price_set.main(["check"]))
        self.assertTrue(printed.getvalue().startswith("DỮ LIỆU GIẢ LẬP"))

    def test_the_folder_says_so_without_the_variable_and_so_does_the_json(self):
        with tempfile.TemporaryDirectory() as name:
            self.assertIn("GIẢ LẬP", self.origin_elsewhere(Path(name)))
            out = Path(name) / "so-sanh.json"
            with (
                contextlib.redirect_stdout(io.StringIO()),
                mock.patch.object(price_set, "verdict_changes", lambda *_, **__: {}),
                mock.patch.object(price_set, "describe", lambda _: ""),
            ):
                price_set.main(["compare", "--json", str(out)])
            self.assertIn("GIẢ LẬP", json.loads(out.read_text("utf-8"))["origin"])

    def origin_elsewhere(self, root):
        with mock.patch.object(data_files, "DATA_ROOT", root):
            return data_files.origin(FOLDER / DATA / "v2")

    def test_the_report_says_so_too(self):
        parts = dict.fromkeys(("algorithm", "verdicts", "allergy", "sensitivity"), mock.DEFAULT)
        with mock.patch.multiple(run, **parts):
            result = run.run(1, False)
        self.assertIn("GIẢ LẬP", result["4_input_data"]["origin"])

    def test_original_altered_and_missing_files(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name).resolve()
            shutil.copytree(FOLDER, root, dirs_exist_ok=True)
            (root / MADE_UP).unlink()
            pins = replace(read_pins(), inputs={REFERENCE: sha256(root / REFERENCE)})
            with (
                mock.patch.object(data_files, "DATA_ROOT", root),
                mock.patch.object(data_files, "read_pins", lambda: pins),
            ):
                self.assertIn("DỮ LIỆU GỐC", data_files.origin(root / DATA))
                self.assertIn("không đối chiếu", data_files.origin(root / "khac"))
                (root / REFERENCE).write_text("x", "utf-8")
                self.assertIn("khác bản gốc", data_files.origin(root / DATA))
                (root / REFERENCE).unlink()
                self.assertIn("thiếu", data_files.origin(root / DATA))

    def test_without_the_research_table_nothing_is_called_independent(self):
        for measure in (input_data.measure_prices, input_data.measure_yields):
            with tempfile.TemporaryDirectory() as name:
                summary = Path(name) / "food_reference.csv"
                summary.write_text(private_data.public_files(FOLDER)[REFERENCE], "utf-8")
                for table in (FOLDER / "none.csv", summary):  # the summary names no sites
                    result = measure(FOLDER / DATA, table)
                    self.assertEqual("NOT MEASURABLE", result["overall"]["status"])
                    self.assertFalse(result["file_present"])


class Copies(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root, self.copy = Path(folder.name) / "repo", Path(folder.name) / "private"
        shutil.copytree(FOLDER, self.root)
        (self.root / DOCUMENT).write_text("một giá\n", "utf-8")
        inputs = [p.relative_to(self.root) for p in (self.root / DATA).rglob("*") if p.is_file()]
        names = [*map(str, inputs), REFERENCE]
        self.pins = Pins(
            inputs={name: sha256(self.root / name) for name in names},
            documents={DOCUMENT: sha256(self.root / DOCUMENT)},
            removed=[CALIBRATION, VERIFICATION, private_data.FIRST_PRICES],
            summarised=[private_data.BUILT, REFERENCE],
            edited=[DOCUMENT],
            stays={},
            observations=TRUTH.observations,
            results={},
        )

    def back_up(self):
        return private_data.back_up(self.copy, self.pins, self.root)

    def failed(self, checks):
        return [check.name for check in checks if check.problems]

    def tree(self):
        return {p: sha256(p) for p in self.copy.rglob("*") if p.is_file()}

    def cells(self, name, change):
        """Rewrites one file of the copy, and pins it, so that only the ledger can disagree."""
        rows = private_data.rows_of(self.copy / name)
        change(rows)
        (self.copy / name).write_text(price_set.as_csv(rows), "utf-8")
        inputs = {**self.pins.inputs, name: sha256(self.copy / name)}
        self.pins = replace(self.pins, inputs=inputs)
        (self.copy / private_data.SUMS).write_text(private_data._sums(self.pins.files), "utf-8")

    def test_a_copy_holds_everything_and_a_second_run_changes_nothing(self):
        checks = self.back_up()
        self.assertEqual([], self.failed(checks))
        self.assertIn(f"{TRUTH.observations}/{TRUTH.observations}", checks[-1].detail)
        before = self.tree()
        self.assertEqual([], self.failed(self.back_up()))
        self.assertEqual(before, self.tree())
        self.assertFalse([p for p in before if p.suffix == ".partial"])
        for path in (self.copy, *self.copy.rglob("*")):
            self.assertEqual(0, path.stat().st_mode & 0o077, path)

    def test_nothing_is_copied_from_a_repository_that_has_changed(self):
        for change in (lambda p: p.unlink(), lambda p: p.write_text("x", "utf-8")):
            with self.subTest():
                change(self.root / DOCUMENT)
                with self.assertRaisesRegex(ConflictError, DOCUMENT):
                    self.back_up()
                self.assertFalse(self.copy.exists())

    def test_a_file_that_differs_is_never_overwritten(self):
        (self.copy / REFERENCE).parent.mkdir(parents=True)
        (self.copy / REFERENCE).write_text("của PO", "utf-8")
        with self.assertRaisesRegex(ConflictError, "không ghi đè"):
            self.back_up()
        self.assertEqual({self.copy / REFERENCE}, set(self.tree()))
        self.assertEqual("của PO", (self.copy / REFERENCE).read_text("utf-8"))

    def test_no_copy_inside_a_repository(self):
        (self.root / ".git").mkdir()
        self.copy = self.root / "private"
        with self.assertRaisesRegex(ConflictError, "Git"):
            self.back_up()
        self.assertFalse(self.copy.exists())

    def test_a_link_to_the_originals_is_no_copy(self):
        self.copy.mkdir()
        (self.copy / "docs").symlink_to(self.root / "docs")
        with self.assertRaisesRegex(ConflictError, "liên kết"):
            self.back_up()
        (self.copy / "docs").unlink()
        self.back_up()
        for name in (DOCUMENT, private_data.SUMS, private_data.LEDGER):
            with self.subTest(name):
                moved = self.copy.with_name("elsewhere")
                (self.copy / name).rename(moved)
                (self.copy / name).symlink_to(moved)
                self.assertTrue(self.failed(private_data.verify(self.copy, self.pins)))
                (self.copy / name).unlink()
                moved.rename(self.copy / name)
        self.assertEqual([], self.failed(private_data.verify(self.copy, self.pins)))

    def test_a_backup_that_was_cut_short_can_be_run_again(self):
        def full(*_):
            raise OSError("hết chỗ")

        with mock.patch.object(private_data.os, "link", full), self.assertRaises(OSError):
            self.back_up()
        self.assertFalse(self.tree())
        (self.copy / DATA).mkdir(parents=True, exist_ok=True)
        (self.copy / DATA / ".yield_observations.csv.partial").write_text("dở", "utf-8")
        self.assertEqual([], self.failed(self.back_up()))

    def restore(self, target):
        """The command itself: its exit code and what it printed."""
        with (
            mock.patch.object(private_data, "read_pins", lambda: self.pins),
            contextlib.redirect_stdout(io.StringIO()) as printed,
        ):
            code = private_data.main(["restore", "--folder", str(self.copy), "--to", str(target)])
        return code, printed.getvalue()

    def test_nothing_is_restored_into_a_repository(self):
        """By none of the ways that lead there, and before the first file is written."""
        self.back_up()
        base = self.copy.parent
        repository, worktree = base / "git", base / "worktree"
        (repository / ".git").mkdir(parents=True)
        (repository / "sub").mkdir()
        worktree.mkdir()
        (worktree / ".git").write_text("gitdir: ../git/.git/worktrees/x\n", "utf-8")
        (base / "link").symlink_to(repository)
        (base / "link-to-sub").symlink_to(repository / "sub")
        for name in ("docs", "sprint"):  # outside, but a folder in it leads into the repository
            (base / f"outside-{name}").mkdir()
        (base / "outside-docs/docs").symlink_to(repository / "sub")
        (base / "outside-sprint/docs").mkdir()
        (base / "outside-sprint/docs/sprint").symlink_to(repository / "sub")
        for name in ("objects", "refs"):
            (base / "bare.git" / name).mkdir(parents=True)
        (base / "bare.git/HEAD").write_text("ref: refs/heads/main\n", "utf-8")
        before = sorted(base.rglob("*"))
        for target in (
            repository,
            repository / "sub",
            repository / "not/yet/there",
            repository / ".git",
            worktree,
            base / "link",
            base / "link/not-yet",
            base / "link-to-sub",
            base / "outside-docs/../git",
            base / "outside-docs",
            base / "outside-sprint",
            base / "bare.git",
            base / "bare.git/sub",
        ):
            with self.subTest(str(target.relative_to(base))):
                with self.assertRaisesRegex(ConflictError, "Git"):
                    private_data.put_back(self.copy, target, self.pins)
                with self.assertRaisesRegex(ConflictError, "Git"):
                    private_data.copy_missing(self.copy, target, self.pins.files)
                code, printed = self.restore(target)
                self.assertEqual(1, code)
                self.assertIn("Git", printed)
                self.assertEqual(before, sorted(base.rglob("*")))

    def test_a_complete_folder_in_a_repository_is_refused_as_well(self):
        self.back_up()
        (self.root / ".git").mkdir()
        self.assertEqual(1, self.restore(self.root)[0])

    def test_not_even_a_temporary_ledger_is_made_in_a_repository(self):
        work = self.copy.with_name("git") / "tmp"
        work.mkdir(parents=True)
        (work.parent / ".git").mkdir()
        with self.assertRaisesRegex(ConflictError, "Git"):
            private_data.make_ledger(self.root, work)
        self.assertEqual([], [*work.iterdir()])

    def test_outside_a_repository_restoring_works(self):
        self.back_up()
        target = self.copy.with_name("new") / "deep"
        code, printed = self.restore(target)
        self.assertEqual((0, len(self.pins.files)), (code, printed.count("Đã chép lại")))
        self.assertEqual([], data_files.differences(target, self.pins.files))
        code, printed = self.restore(target)
        self.assertEqual((0, "Không thiếu file nào.\n"), (code, printed))

    def test_damage_to_the_copy_is_seen(self):
        self.back_up()
        (ledger,) = (self.copy / private_data.LEDGER).glob("*.sqlite3")
        for path, damaged, expected in (
            (self.copy / CALIBRATION, b"x", "File khớp SHA-256"),
            (self.copy / DOCUMENT, None, "File khớp SHA-256"),
            (self.copy / private_data.SUMS, b"x", "SHA256SUMS đúng"),
            (ledger, ledger.read_bytes()[:9000], "Khôi phục thử sổ giá"),
            (ledger, None, "Bản sao lưu sổ giá"),
        ):
            with self.subTest(path.name, gone=damaged is None):
                original = path.read_bytes()
                path.write_bytes(damaged) if damaged else path.unlink()
                self.assertIn(expected, self.failed(private_data.verify(self.copy, self.pins)))
                path.write_bytes(original)
        self.assertEqual([], self.failed(private_data.verify(self.copy, self.pins)))

    def test_a_sound_ledger_of_other_prices_is_not_accepted(self):
        self.back_up()
        last = "Sổ đã khôi phục khớp từng ô của CSV"
        for change in (
            lambda rows: rows.pop(),
            lambda rows: rows.append({**rows[-1], "observation_id": "thêm"}),
            lambda rows: rows[0].update(price_vnd="1"),
            lambda rows: rows.append(rows[0]),
        ):
            with self.subTest():
                kept = (self.copy / CALIBRATION).read_bytes()
                self.cells(CALIBRATION, change)
                self.assertEqual([last], self.failed(private_data.verify(self.copy, self.pins)))
                (self.copy / CALIBRATION).write_bytes(kept)

    def test_every_column_is_compared(self):
        with tempfile.TemporaryDirectory() as work:
            ledger = SqlitePriceLedger.open(private_data.make_ledger(self.root, Path(work)))
            stored = {row.id: row for row in ledger.observations()}
        self.assertEqual(
            ([], TRUTH.observations), private_data.compare_observations(self.root, stored)
        )
        first = next(iter(stored))
        for field in ("ingredient_id", "currency"):
            other = {**stored, first: replace(stored[first], **{field: "khác"})}
            wrong, _ = private_data.compare_observations(self.root, other)
            self.assertEqual([f"{first}: khác ở {field}"], wrong)
        columns = {*private_data.TEXTS, *private_data.NUMBERS, *private_data.ANSWERS}
        self.assertEqual({*price_set.COLUMNS} - {"observation_id", "ingredient_id"}, columns)
        rows = private_data.rows_of(self.root / CALIBRATION)
        for column in (*columns, "ingredient_id"):
            value = "7" if column in private_data.NUMBERS else "khác"
            if column in private_data.ANSWERS:
                value = "no" if rows[0][column] == "yes" else "yes"
            changed = [{**rows[0], column: value}, *rows[1:]]
            (self.root / CALIBRATION).write_text(price_set.as_csv(changed), "utf-8")
            with self.subTest(column):
                wrong, _ = private_data.compare_observations(self.root, stored)
                # Another ingredient is also another specification.
                self.assertEqual(2 if column == "ingredient_id" else 1, len(wrong), wrong)

    def test_what_is_missing_comes_back_and_what_was_edited_stays(self):
        self.back_up()
        original = (self.root / CALIBRATION).read_bytes()
        for name in self.pins.removed:
            (self.root / name).unlink()
        (self.root / DOCUMENT).write_text("đã gỡ theo D-84\n", "utf-8")
        written, changed = private_data.put_back(self.copy, self.root, self.pins)
        self.assertEqual((sorted(self.pins.removed), [DOCUMENT]), (sorted(written), changed))
        self.assertEqual(original, (self.root / CALIBRATION).read_bytes())
        self.assertEqual("đã gỡ theo D-84\n", (self.root / DOCUMENT).read_text("utf-8"))

    def test_the_benchmark_is_the_same_or_the_difference_is_told(self):
        self.back_up()
        results = private_data.benchmark(self.root)
        self.assertTrue(results["ledger_gives_v2"] and results["v2_is_what_the_rows_give"])
        self.pins = replace(self.pins, results=results)
        self.assertEqual([], self.failed(private_data.check_benchmark(self.copy, self.pins)[0]))

        def cheaper(rows):
            # A price that counts, in a set whose sums do not have to change by much.
            row = next(r for r in rows if r["read_method"] == "direct" and r["type_ok"] == "yes")
            row["price_vnd"] = str(int(row["price_vnd"]) - 1000)

        self.cells(VERIFICATION, cheaper)
        failed = self.failed(private_data.check_benchmark(self.copy, self.pins)[0])
        self.assertIn("Kết quả digest", failed)
        (self.copy / VERIFICATION).unlink()
        checks, found = private_data.check_benchmark(self.copy, self.pins)
        self.assertEqual((["Dữ liệu đầu vào là bản gốc"], {}), (self.failed(checks), found))


class PublicFiles(unittest.TestCase):
    """No source has given its permission, so not even a median of many shops is public (D-86)."""

    def test_no_price_is_in_them_however_many_shops_it_has(self):
        self.assertGreaterEqual(max(TRUTH.sellers.values()), 5)
        public = private_data.public_files(FOLDER)
        secret = {*TRUTH.v2.values(), *TRUTH.low.values(), *TRUTH.high.values()}
        for name, text in public.items():
            header, *lines = csv.reader(io.StringIO(text))
            self.assertFalse([c for c in header if "price" in c or c in ("low", "high")], name)
            cells = {cell for line in lines for cell in line}
            self.assertFalse({str(price) for price in secret} & cells, name)
            for row in private_data.rows_of(FOLDER / REFERENCE):
                self.assertNotIn(row["reference_price"], text)
        self.assertEqual({}, private_data.traces(public.items(), FOLDER, {}))

    def test_a_portion_read_at_a_shop_with_prices_is_left_out(self):
        text = private_data.public_files(FOLDER)[private_data.PORTIONS]
        before = private_data.rows_of(FOLDER / private_data.PORTIONS)
        after = list(csv.DictReader(io.StringIO(text)))
        self.assertEqual((2, [before[1]]), (len(before), after))

    def test_the_number_of_shops_and_the_description_stay(self):
        text = private_data.public_files(FOLDER)[private_data.BUILT]
        rows = {row["ingredient_id"]: row for row in csv.DictReader(io.StringIO(text))}
        self.assertEqual(TRUTH.sellers, {name: int(row["sellers"]) for name, row in rows.items()})
        for name, row in rows.items():
            self.assertEqual(price_set.SPECS[name].label, row["specification"])
        self.assertFalse({"seller_groups", "observation_ids"} & next(iter(rows.values())).keys())

    def test_no_shop_is_named(self):
        for text in private_data.public_files(FOLDER).values():
            self.assertNotIn("mau-", text)


class Audit(unittest.TestCase):
    def setUp(self):
        self.catalogue = {"dishes": [{"price": 555_555}]}
        row = private_data.rows_of(FOLDER / CALIBRATION)[0]
        self.price, self.shop = int(row["price_vnd"]), row["seller_group"]

    def found(self, text):
        return private_data.traces([("a.md", text)], FOLDER, self.catalogue)

    def test_a_price_beside_a_shop_is_found_however_it_is_written(self):
        dotted = f"{self.price:,}".replace(",", ".")
        spaced = dotted.replace(".", " ")
        for text in (f"{self.price}", f"{self.price:,}", f"{dotted}đ", spaced, f"x,{self.price},"):
            trace = self.found(f"dòng đầu\n{self.shop}: {text}")["a.md"]
            self.assertEqual((2,), trace.lines, text)
            self.assertTrue(trace.matters)
        thousands = next(p for p in sorted(private_data._prices(FOLDER)) if p % 1000 == 0)
        for text in (f"{thousands // 1000}k", f"{thousands // 1000} nghìn"):
            self.assertTrue(self.found(f"{self.shop} {text}")["a.md"].matters, text)
        # The number before it is another one: 2 packs, or a size.
        for text in (f"2 {dotted}", f"20 {self.price:,}", f"1 {spaced}", f"cỡ 20-30 {spaced}"):
            self.assertTrue(self.found(f"{self.shop} {text}")["a.md"].matters, text)
        for text in (spaced.replace(" ", "\u00a0"), spaced.replace(" ", "_")):
            self.assertTrue(self.found(f"{self.shop} {text}")["a.md"].matters, text)

    def test_a_median_of_many_shops_is_found_too(self):
        for truth in (TRUTH.v2, TRUTH.observed, TRUTH.holdout_prices):
            for name, price in truth.items():
                with self.subTest(name):
                    self.assertTrue(self.found(f"{self.shop} {price}"))

    def test_the_raw_files_themselves_are_found(self):
        """Their separator is a comma, which elsewhere belongs to the number."""
        for name in private_data.RAW:
            text = (FOLDER / name).read_text("utf-8")
            trace = private_data.traces([("moi.csv", text)], FOLDER, self.catalogue)["moi.csv"]
            self.assertTrue(trace.matters)
            amounts = [int(row["price_vnd"] or 0) for row in private_data.rows_of(FOLDER / name)]
            # Below that an amount is too often something else.
            self.assertEqual(sum(amount >= 10_000 for amount in amounts), len(trace.lines))

    def test_what_proves_nothing_is_not_reported(self):
        for text in (
            f"{self.price}",
            self.shop,
            f"{self.shop} 555.555",
            f"{self.shop} 1{self.price}",
        ):
            self.assertFalse([t for t in self.found(text).values() if t.matters], text)

    def test_unknown_places_and_other_versions_fail(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            for path, text in ((private_data.CATALOGUE, "{}"), ("goc.csv", "x"), ("sua.md", "x")):
                (root / path).parent.mkdir(parents=True, exist_ok=True)
                (root / path).write_text(text, "utf-8")
            pin = sha256(root / "goc.csv")
            pins = replace(
                read_pins(),
                inputs={"goc.csv": pin},
                documents={"sua.md": pin},
                removed=["goc.csv"],
                summarised=[],
                edited=["sua.md"],
                stays={},
            )
            texts = [("moi.md", f"{self.shop} {self.price}")]

            def audit():
                with mock.patch.object(private_data, "tracked_texts", lambda _: texts):
                    return private_data.audit(FOLDER, pins, root)

            lines, count = audit()
            self.assertEqual({"to_clean": 2, "to_check": 0, "unknown": 1}, count)
            self.assertNotIn(str(self.price), "\n".join(lines))
            # A round amount without a shop is enough in a file that had to be cleaned.
            texts[0] = ("sua.md", f"{self.price}")
            (root / "goc.csv").write_text("bản khác", "utf-8")
            (root / "sua.md").write_text(texts[0][1], "utf-8")
            self.assertEqual({"to_clean": 0, "to_check": 1, "unknown": 1}, audit()[1])
            (root / "goc.csv").unlink()
            pins = replace(pins, stays={"sua.md": {"why": "đã đọc", "lines": 1}})
            self.assertEqual({"to_clean": 0, "to_check": 0, "unknown": 0}, audit()[1])
            texts[0] = ("sua.md", f"{self.price}\n{self.price}")
            self.assertEqual({"to_clean": 0, "to_check": 1, "unknown": 0}, audit()[1])
            texts.clear()
            self.assertEqual({"to_clean": 0, "to_check": 0, "unknown": 0}, audit()[1])

    def test_a_summary_must_be_the_public_one_and_other_files_may_not_grow(self):
        with tempfile.TemporaryDirectory() as name:
            root, built = Path(name), private_data.BUILT
            for path, text in ((private_data.CATALOGUE, "{}"), (built, "x\n")):
                (root / path).parent.mkdir(parents=True, exist_ok=True)
                (root / path).write_text(text, "utf-8")
            pins = replace(
                read_pins(),
                inputs={built: "bản gốc"},
                documents={},
                removed=[],
                summarised=[built],
                edited=[],
                stays={"giu.md": {"why": "trùng số", "lines": 1}},
            )
            texts = [("giu.md", f"{self.price}")]
            with mock.patch.object(private_data, "tracked_texts", lambda _: texts):
                self.assertEqual(1, private_data.audit(FOLDER, pins, root)[1]["to_check"])
                (root / built).write_text(private_data.public_files(FOLDER)[built], "utf-8")
                self.assertEqual(0, private_data.audit(FOLDER, pins, root)[1]["to_check"])
                texts[0] = ("giu.md", f"{self.price}\n{self.price}")
                self.assertEqual(1, private_data.audit(FOLDER, pins, root)[1]["to_check"])


class Plan(unittest.TestCase):
    def test_every_file_of_the_plan_is_pinned_once(self):
        pins = read_pins()
        steps = [*pins.removed, *pins.summarised, *pins.edited]
        self.assertEqual(len(steps), len(set(steps)))
        self.assertLessEqual(set(steps), pins.files.keys())
        self.assertLessEqual({*private_data.RAW, private_data.FIRST_PRICES}, set(pins.removed))
        self.assertEqual(294, pins.observations)
        # An edited document may be kept with amounts that only happen to be a price; data may not.
        self.assertFalse(set(pins.stays) & {*pins.removed, *pins.summarised})

    def test_the_published_results_hold_no_price_of_one_shop(self):
        text = json.dumps(read_pins().results)
        self.assertNotIn('dishes"', text.replace('n_dishes"', ""))
        self.assertNotIn("SEA", text)


if __name__ == "__main__":
    unittest.main()
