"""Price set V2: the written rules, the build, and a comparison that can come out badly."""

import contextlib
import csv
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from accuracy import price_set
from accuracy.price_set import CALIBRATION, REFERENCE, RIGHTS, VERIFICATION, DataError
from tests.support import menu_of

ROW = {
    "observation_id": "1",
    "ingredient_id": "SEA03",
    "status": "read",
    "product_name": "Ghẹ xanh",
    "form": "live",
    "size_low": "3",
    "size_high": "4",
    "size_unit": "con_per_kg",
    "type_ok": "yes",
    "city": "Hà Nội",
    "seller_group": "a",
    "price_quote": "600.000đ/kg",
    "price_vnd": "600000",
    "quantity": "1",
    "unit": "kg",
    "unit_explicit": "yes",
    "piece_g_low": "",
    "piece_g_high": "",
    "several_prices_unclear": "no",
    "promo": "no",
    "in_stock": "yes",
    "price_type": "retail",
    "source_url": "https://a.example.vn/ghe",
    "source_date": "",
    "read_date": "2026-12-28",
    "comment": "",
    "species": "ghe_xanh",
    "commercial_grade": "",
    "read_method": "ai_reader",
}
NO_SIZE = {"size_low": "", "size_high": "", "size_unit": ""}


def row(**changed):
    if "seller_group" in changed:
        changed.setdefault("source_url", f"https://{changed['seller_group']}.example.vn/ghe")
    return {**ROW, **changed}


def reason(**changed):
    found = next(price_set.broken_rules(row(**changed), {"a"}.__contains__), None)
    return found.split()[0] if found else None


class Rules(unittest.TestCase):
    def test_each_rule(self):
        for changed, expected in (
            ({}, None),
            ({"seller_group": "b"}, "quyền"),
            ({"status": "blocked"}, "R1"),
            ({"price_quote": ""}, "R1"),
            ({"unit_explicit": "no"}, "R2"),
            ({"piece_g_low": "200", "piece_g_high": "300"}, None),
            ({"piece_g_low": "200", "piece_g_high": "301"}, "R3"),
            ({"several_prices_unclear": "yes"}, "R4"),
            ({"form": "frozen"}, "R5"),
            ({"type_ok": "no"}, "R5"),
            (NO_SIZE, "R5"),
            ({"size_low": "6", "size_high": "8"}, "R5"),
            ({"size_low": "250", "size_high": "300", "size_unit": "g_each"}, None),
            ({"price_type": "wholesale"}, "R6"),
            ({"promo": "yes", "in_stock": "no"}, None),
        ):
            with self.subTest(changed):
                self.assertEqual(reason(**changed), expected)

    def test_a_clam_of_another_or_unknown_species_has_no_price(self):
        clam = {"size_low": "13", "size_high": "20", "ingredient_id": "SEA10"}
        self.assertIsNone(reason(**clam, species="ngao_san"))
        for species in ("UNKNOWN", "khac", "ngao_trang"):
            self.assertEqual(reason(**clam, species=species), "R5")

    def test_squid_without_a_size_is_not_given_one(self):
        for ingredient, expected in (("SEA07", "R5"), ("SEA07L", None), ("SEA07S", None)):
            self.assertEqual(reason(ingredient_id=ingredient, form="frozen"), expected)

    def test_how_high_the_price_is_never_matters(self):
        for price in ("1000", "600000", "90000000"):
            self.assertIsNone(reason(price_vnd=price))

    def test_loosening_one_rule_does_not_admit_a_row_that_breaks_another(self):
        data = price_set.Data([], [], frozenset("a"))
        no_size = row(**NO_SIZE)
        both = row(**NO_SIZE, several_prices_unclear="yes")
        self.assertFalse(data.passes(no_size))
        self.assertTrue(data.passes(no_size, {price_set.NO_SIZE}))
        self.assertFalse(data.passes(both, {price_set.NO_SIZE}))
        self.assertFalse(data.passes(both, {price_set.UNCLEAR_PRICES}))
        self.assertTrue(data.passes(both, {price_set.NO_SIZE, price_set.UNCLEAR_PRICES}))

    def test_spread_between_shops(self):
        shops = [
            row(seller_group=s, price_vnd=p)
            for s, p in zip("abcd", ("100", "100", "100", "150"), strict=True)
        ]
        found = price_set.seller_spread(price_set.Data(shops, [], frozenset("abcd")))
        self.assertEqual(found, {"by_ingredient": {"SEA03": 0}, "median": 0})
        found = price_set.seller_spread(price_set.Data(shops[1:], [], frozenset("abcd")))
        self.assertEqual(found, {"by_ingredient": {}, "median": None})

    def test_every_sample_price_has_a_specification(self):
        self.assertEqual(set(price_set.SPECS), set(price_set.DISH_OF))
        self.assertEqual(set(price_set.v1_prices()), set(price_set.SPECS))


class Files(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def write(self, calibration=(), verification=()):
        tables = {CALIBRATION: calibration, VERIFICATION: verification}
        sellers = {r["seller_group"] for rows in tables.values() for r in rows}
        rights = [
            dict.fromkeys(price_set.RIGHTS_COLUMNS, "") | {"seller_group": s, "use": "yes"}
            for s in sellers
        ]
        for name, columns, rows in (
            (CALIBRATION, price_set.COLUMNS, calibration),
            (VERIFICATION, price_set.COLUMNS, verification),
            (RIGHTS, price_set.RIGHTS_COLUMNS, rights),
        ):
            with (self.folder / name).open("w", encoding="utf-8", newline="") as file:
                writer = csv.DictWriter(file, columns)
                writer.writeheader()
                writer.writerows(
                    {**r, "observation_id": f"{name[:8]}{n}"} if "status" in r else r
                    for n, r in enumerate(rows)
                )

    def run_command(self, *arguments):
        with contextlib.redirect_stdout(io.StringIO()) as printed:
            status = price_set.main([*arguments, "--folder", str(self.folder)])
        return status, printed.getvalue()

    def test_v2_is_the_middle_seller_and_one_shop_counts_once(self):
        self.write(
            [row(seller_group="a", price_vnd=p) for p in ("900000", "910000", "920000")]
            + [row(seller_group="b"), row(seller_group="c", price_vnd="500400")]
        )
        built = {r["ingredient_id"]: r for r in price_set.build(price_set.load(self.folder))}
        crab = built["SEA03"]
        self.assertEqual(
            (crab["price_per_kg"], crab["low"], crab["high"]), (600000, 500400, 910000)
        )
        self.assertEqual((crab["evidence"], crab["observations"]), ("SUPPORTED", 5))
        self.assertEqual((built["SEA01"]["evidence"], built["SEA01"]["price_per_kg"]), ("NONE", ""))

    def test_check_notices_an_edited_price(self):
        self.write([row()])
        self.assertEqual(self.run_command("build")[0], 0)
        self.assertEqual(self.run_command("check")[0], 0)
        path = self.folder / REFERENCE
        path.write_text(path.read_text("utf-8").replace("600000", "500000", 1), encoding="utf-8")
        self.assertEqual(self.run_command("check")[0], 1)

    def test_building_does_not_need_the_verification_rows(self):
        self.write([row()])
        (self.folder / VERIFICATION).unlink()
        self.assertEqual(self.run_command("build")[0], 0)

    def test_a_seller_in_both_sets_is_refused(self):
        self.write([row()], [row()])
        with self.assertRaisesRegex(DataError, "cả hai tập"):
            price_set.load(self.folder)
        self.write(
            [row()], [row(seller_group="b", ingredient_id="SEA05", source_url=ROW["source_url"])]
        )
        with self.assertRaisesRegex(DataError, "cả hai tập"):
            price_set.load(self.folder)

    def test_bad_rows_are_errors(self):
        for changed in (
            {"status": "ok"},
            {"unit_explicit": "có"},
            {"size_high": ""},
            {"unit": "con"},
            {"source_url": "a.example.vn"},
            {"form": "sống"},
            {"read_method": ""},
            {"read_method": "not_read"},
            {"status": "blocked"},
            {"commercial_grade": "vừa"},
            {"commercial_grade": "lon"},
            {"ingredient_id": "SEA07L", "commercial_grade": "nho"},
            {"ingredient_id": "SEA07L"},
        ):
            with self.subTest(changed):
                self.write([{**ROW, **changed}])
                self.assertEqual(self.run_command("build")[0], 1)

    def test_a_worse_v2_is_reported_as_worse(self):
        """V1 prices are observed exactly, and V2 is built from shops twice as dear."""
        with mock.patch.object(
            price_set, "verdict_changes", lambda *_, **__: {"changed": 0, "situations": 0}
        ):
            v1 = price_set.v1_prices()
            chosen = {
                "SEA04": "cooked",
                "SEA06": "cooked",
                "FIS01": "cut",
                "MEA01": "cut",
                "MEA05": "fillet",
            }

            def shop(name, factor):
                return [
                    row(
                        seller_group=name,
                        ingredient_id=i,
                        form=form,
                        price_vnd=str(round(v1[i] * factor)),
                        **NO_SIZE,
                    )
                    for i, form in chosen.items()
                ]

            self.write(shop("a", 2), [r for name in "xyz" for r in shop(name, 1)])
            self.assertEqual(self.run_command("build")[0], 0)
            result = price_set.compare(self.folder)
        self.assertEqual(result["main"]["v1"]["wape"], 0)
        self.assertAlmostEqual(result["main"]["v2"]["bias"], 1, places=2)
        self.assertGreater(result["ranges_95"]["v2_minus_v1_wape"][0], 0.9)
        self.assertGreater(result["ranges_95_all_sources"]["v2_minus_v1_wape"][0], 0.9)
        self.assertEqual(result["dishes"][0]["error_share"]["v1"], 0)
        self.assertAlmostEqual(sum(d["error_share"]["v2"] for d in result["dishes"]), 1)
        self.assertEqual(result["main"]["v2"]["coverage"]["inside"], 0)

    def test_too_few_dishes_give_no_figure(self):
        self.write([row()], [row(seller_group=s) for s in "xyz"])
        self.run_command("build")
        self.assertEqual(price_set.compare(self.folder)["main"]["v2"]["status"], "NOT MEASURABLE")


class Verdicts(unittest.TestCase):
    def test_a_price_v2_lacks_stays(self):
        shrimp = next(d for d in menu_of("premium")[0] if d.id == "tom-su")
        self.assertEqual(price_set.repriced(shrimp, {}), shrimp)
        self.assertEqual(price_set.repriced(shrimp, {"SEA01": 5.0}).price.price_per_kg, 5)

    def test_a_missing_price_can_be_left_missing_and_never_becomes_zero(self):
        shrimp = next(d for d in menu_of("premium")[0] if d.id == "tom-su")
        self.assertIsNone(price_set.repriced(shrimp, {}, missing_stays=False).price)
        found = price_set.verdict_changes({}, missing_stays=False)
        self.assertEqual(found["changed"], found["situations"])
        self.assertEqual({c.split(" -> ")[1] for c in found["changes"]}, {"insufficient_data"})

    def test_a_dish_whose_kind_is_unknown_gets_no_price_of_a_guessed_kind(self):
        prices = dict.fromkeys(price_set.SPECS, 5.0)
        dishes = {d.id: d for d in price_set.demo_dishes()}
        for dish_id in price_set.KIND_UNKNOWN:
            with self.subTest(dish_id):
                dish = dishes[dish_id]
                self.assertEqual(price_set.repriced(dish, prices), dish)
                self.assertIsNone(price_set.repriced(dish, prices, missing_stays=False).price)

    def test_cheaper_goods_put_a_favourable_answer_below_the_ticket(self):
        half = {i: p / 2 for i, p in price_set.v1_prices().items()} | {"SEA07": 200_000.0}
        found = price_set.verdict_changes(half, ["SEA01"])
        self.assertGreater(found["favourable_with_v1"], 0)
        self.assertEqual(found["of_those_now_below_ticket"], found["favourable_with_v1"])
        self.assertTrue(0 < found["median_checked_share_of_value"] < 1)

    def test_same_prices_change_nothing(self):
        found = price_set.verdict_changes(price_set.v1_prices())
        self.assertEqual((found["changed"], found["median_value_ratio"]), (0, 1))
        self.assertGreater(found["situations"], 0)


if __name__ == "__main__":
    unittest.main()
