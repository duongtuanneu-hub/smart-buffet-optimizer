"""The benchmark must be able to fail: every reference here is also handed a wrong engine."""

import contextlib
import csv
import io
import json
import tempfile
import unittest
from dataclasses import replace
from datetime import date
from fractions import Fraction
from pathlib import Path
from unittest import mock

from accuracy import (
    algorithm,
    allergy,
    input_data,
    observations,
    run,
    sensitivity,
    validate_data,
    verdicts,
)
from accuracy import reference as ref
from smart_buffet.modules.optimizer.engine.domain.policy import (
    DEFAULT_POLICY,
    EatingStyle,
    StyleRule,
)
from smart_buffet.modules.optimizer.engine.use_cases import evaluation as engine
from smart_buffet.modules.optimizer.engine.use_cases.evaluation import Evaluator
from smart_buffet.shared.models import AllergenGroup, AllergenStatus, Dish, DishGroup
from tests.support import diner, fixture_dishes, menu_of

SHELLFISH = AllergenGroup.CRUSTACEANS


def engine_with(**changes):
    return Evaluator(replace(DEFAULT_POLICY, **changes))


class Reference(unittest.TestCase):
    """The reference is checked against answers known without any program."""

    def test_break_even_first_and_stable(self):
        values = [Fraction(v) for v in (0, 10, 5, 10, 11)]
        self.assertEqual(ref.break_even(values, 10, 5), (5, 15))
        self.assertEqual(ref.break_even(values, 12, 5), (None, None))
        self.assertEqual(ref.break_even(values[:3], 10, 5), (5, None))

    def test_published_case_study(self):
        """TV-46 and TV-50: numbers written down before the engine existed."""
        nine, _, stars = fixture_dishes("case_study_9")
        vegetables, _, more = fixture_dishes("vegetables_2")
        meal = ref.ReferenceMeal(nine + vegetables, diner(stars={**stars, **more}), DEFAULT_POLICY)
        expected = {"max_value": 793275, "balanced": 635104, "personalized": 663812}
        for style in EatingStyle:
            curves = meal.curves(style, by_group=True)
            self.assertEqual(round(curves.base[90]), expected[style.value])
        nine_only = ref.ReferenceMeal(nine, diner(), DEFAULT_POLICY)
        curves = nine_only.curves(EatingStyle.MAX_VALUE, by_group=True)
        self.assertEqual(ref.break_even(curves.base, 675000, 5)[1], 360)

    def test_portion_rounding(self):
        dish = replace(menu_of("premium")[0][0], portion_g=187.5, edible_ratio=0.28)
        _, grams = ref.portion(dish, ref.Scenario.BASE, DEFAULT_POLICY, False)
        self.assertEqual(grams, 55)
        _, grams = ref.portion(replace(dish, portion_g=4), ref.Scenario.BASE, DEFAULT_POLICY, False)
        self.assertEqual(grams, 5)


class Algorithm(unittest.TestCase):
    def failures(self, evaluator=None):
        result = algorithm.measure(3, 12, 4, 4, evaluator=evaluator)
        checks = result["checks"]
        return {n for n, counts in checks.items() if counts["failures"]}, result

    def test_the_engine_agrees(self):
        failed, result = self.failures()
        self.assertEqual(failed, set(), result["examples"])
        self.assertEqual(result["optimality_gap"]["below_optimum"], 0)
        self.assertGreater(result["checks"]["value_at_each_capacity"]["n"], 5000)

    def test_a_wrong_group_cap_is_caught(self):
        failed, _ = self.failures(engine_with(group_cap_g=400))
        self.assertLessEqual({"value_at_each_capacity", "group_cap_kept"}, failed)

    def test_too_many_portions_are_caught(self):
        self.assertIn("max_portions_kept", self.failures(engine_with(default_max_portions=5))[0])

    def test_a_worse_menu_is_caught(self):
        """An engine that ignores the diner's rule still adds up its own menu correctly."""
        styles = {**DEFAULT_POLICY.styles, EatingStyle.BALANCED: StyleRule(decay=0.9)}
        failed, result = self.failures(engine_with(styles=styles))
        self.assertIn("vegetable_minimum_kept_if_possible", failed)
        self.assertGreater(result["optimality_gap"]["below_optimum"], 0)
        self.assertGreater(result["optimality_gap"]["largest_share"], 0)

    def test_a_wrong_break_even_is_caught(self):
        with mock.patch.object(engine, "break_even_of", engine.first_break_even_of):
            self.assertEqual(self.failures()[0], {"stable_break_even"})


class Verdicts(unittest.TestCase):
    def measure(self, evaluator=None):
        return verdicts.measure(5, 12, 4, evaluator=evaluator)

    def test_the_engine_agrees(self):
        result = self.measure()
        self.assertEqual(result["failures"], 0, result["examples"])
        unclear = result["by_kind"]["some_answers_missing"]
        self.assertGreater(unclear["insufficient"], 0)
        self.assertLess(unclear["insufficient"], unclear["verdicts"])
        self.assertGreater(result["by_distance_to_threshold"]["within_1_dong"]["verdicts"], 100)

    def test_optimism_shows_as_false_positives_next_to_the_threshold(self):
        with mock.patch.object(engine, "reaches", lambda value, price: 0 < value >= price - 2):
            result = self.measure()
        near = result["by_distance_to_threshold"]["within_1_dong"]
        self.assertGreater(near["false_positive"], 0)
        self.assertGreater(near["favourable_at_a_loss"], 0)
        self.assertEqual(result["by_distance_to_threshold"]["further_away"]["false_positive"], 0)

    def test_pessimism_shows_as_false_negatives(self):
        with mock.patch.object(engine, "reaches", lambda value, price: value - 2 >= price):
            result = self.measure()
        self.assertGreater(result["by_kind"]["all_answers_known"]["false_negative"], 0)

    def test_a_verdict_given_without_enough_data_is_caught(self):
        with mock.patch.object(engine.Evaluator, "_gap_finder", lambda *_: engine._GapFinder(_[2])):
            result = self.measure()
        unclear = result["by_kind"]["some_answers_missing"]
        self.assertEqual(unclear["insufficient"], 0)
        self.assertGreater(unclear["insufficient_expected"], 0)
        self.assertGreater(result["failures"], 0)


class AllergyFilter(unittest.TestCase):
    def small(self, evaluator=None, dishes=1):
        menus = list(allergy.small_menus(dishes))
        with (
            mock.patch.object(allergy, "small_menus", lambda size: menus),
            mock.patch.object(allergy, "one_dish_menus", lambda: menus),
        ):
            return allergy.measure(evaluator=evaluator)

    def test_nothing_forbidden_is_served(self):
        result = self.small()
        self.assertEqual(result["failures"], 0, result["examples"])
        self.assertEqual(result["whole_engine"]["assignments"], 75)
        self.assertGreater(result["whole_engine"]["dishes_that_must_stay_out"], 50)

    def test_the_oracle(self):
        def dish(group, said=None):
            return Dish("d", "d", group, allergens={} if said is None else {SHELLFISH: said})

        no = AllergenStatus.NOT_REPORTED
        self.assertTrue(allergy.may_be_served(dish(DishGroup.MEAT, no), [SHELLFISH]))
        self.assertFalse(allergy.may_be_served(dish(DishGroup.CRUSTACEAN, no), [SHELLFISH]))
        for said in (None, *AllergenStatus):
            if said is not no:
                self.assertFalse(allergy.may_be_served(dish(DishGroup.MEAT, said), [SHELLFISH]))

    def test_a_leaking_filter_is_caught(self):
        class Trusting(Evaluator):
            """Takes "nobody asked" for "not used"."""

            def evaluate(self, dishes, price, profile, style=None, *args):
                answered = [
                    d.with_allergen(group, AllergenStatus.NOT_REPORTED)
                    if d.allergen_status(group) is AllergenStatus.UNVERIFIED
                    else d
                    for d in dishes
                    for group in list(profile.allergens)[:1]
                ]
                return super().evaluate(answered, price, profile, style, *args)

        whole = self.small(Trusting())["whole_engine"]
        self.assertGreater(whole["forbidden_dish_served"], 0)
        self.assertGreater(whole["value_counts_other_dishes"], 0)

    def test_an_engine_that_trusts_answers_over_ingredients_is_caught(self):
        with mock.patch("smart_buffet.shared.models.ALLERGEN_OF_GROUP", {}):
            result = self.small()
        self.assertGreater(result["filter"]["forbidden_dish_let_in"], 0)
        self.assertGreater(result["whole_engine"]["forbidden_dish_served"], 0)


def match(name, catalogue, group="fish", **sources):
    target = input_data.Target(name, name, group, catalogue)
    return input_data.Match(target, sources, len(sources))


class Metrics(unittest.TestCase):
    def test_by_hand(self):
        """Observed 100, 200, 300, 200, 200; the catalogue is off by +10, -20, 0, +50, 0."""
        matches = [
            match("a", 110, x=100),
            match("b", 180, x=150, y=200, z=900),
            match("c", 300, y=300),
            match("d", 250, z=100, x=300),
            match("e", 200, z=200),
        ]
        found = input_data.metric(matches)
        self.assertEqual(found["mae"], 16)
        self.assertEqual(found["wape"], 0.08)
        self.assertEqual(found["bias"], 0.04)
        self.assertEqual((found["n_dishes"], found["n_independent_sources"]), (5, 3))
        # Shares of the catalogue: .91, .83, 1.11, 5.0, 1.0, .4, 1.2, 1.0
        inside = input_data.coverage(matches, 0.65, 1.5)
        self.assertEqual((inside["inside"], inside["below"], inside["above"]), (6, 1, 1))

    def test_too_little_data_gives_no_figure(self):
        five_dishes_two_shops = [match(name, 100, x=90, y=95) for name in "abcde"]
        two_dishes_three_shops = [match(name, 100, x=90, y=95, z=99) for name in "ab"]
        for matches in ([], five_dishes_two_shops, two_dishes_three_shops):
            for found in (input_data.metric(matches), input_data.coverage(matches, 0.5, 2)):
                self.assertEqual(found["status"], "NOT MEASURABLE")
                self.assertTrue(found["reason"])
                self.assertNotIn("mae", found)
                self.assertNotIn("inside", found)
        self.assertEqual(input_data.metric(two_dishes_three_shops, 2)["status"], "measured")


PRICE_ROW = {
    "observation_id": "P1",
    "ingredient_id": "SEA03",
    "ingredient_name": "Ghẹ xanh sống",
    "dish_ids": "ghe",
    "form": "live",
    "size_grade": "",
    "price_type": "retail",
    "city": "",
    "seller": "Shop",
    "seller_group": "shop",
    "price_vnd": "300000",
    "quantity": "500",
    "unit": "g",
    "price_per_kg": "600000",
    "conversion_note": "",
    "source_url": "https://shop.example.vn/ghe",
    "source_date": "",
    "observed_date": "2026-12-28",
    "evidence_level": "page",
    "collection": "holdout",
    "note": "",
}
YIELD_ROW = {
    "observation_id": "Y1",
    "ingredient_id": "SEA03",
    "ingredient_name": "Ghẹ xanh",
    "dish_ids": "ghe",
    "measure": "edible_ratio",
    "value": "0.4",
    "unit": "tỷ lệ",
    "basis": "",
    "species_in_source": "Portunus",
    "species_match": "same",
    "source_name": "Paper",
    "source_url": "https://paper.example.org/1",
    "observed_date": "2026-12-28",
    "collection": "holdout",
    "note": "",
}


class ObservationFiles(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def write(self, prices=(), yields=()):
        for name, columns, template, rows in (
            (observations.PRICES_FILE, observations.PRICE_COLUMNS, PRICE_ROW, prices),
            (observations.YIELDS_FILE, observations.YIELD_COLUMNS, YIELD_ROW, yields),
        ):
            with (self.folder / name).open("w", encoding="utf-8", newline="") as file:
                writer = csv.DictWriter(file, columns)
                writer.writeheader()
                writer.writerows(
                    {**template, "observation_id": str(n), **row} for n, row in enumerate(rows)
                )

    def errors(self, **changed):
        self.write([changed])
        table = observations.read_prices(self.folder, date(2026, 12, 28))
        return [problem.message for problem in table.problems if problem.is_error]

    def test_a_good_row(self):
        self.assertEqual(self.errors(), [])
        self.assertEqual(self.errors(dish_ids="", source_date="2026-12-01"), [])

    def test_each_bad_value_is_reported(self):
        for changed in (
            {"price_per_kg": "60000"},
            {"price_vnd": "300.000đ"},
            {"quantity": "0"},
            {"unit": "con"},
            {"form": "sống"},
            {"price_type": "giá sỉ"},
            {"collection": "test"},
            {"evidence_level": "memory"},
            {"source_url": "shop.example.vn"},
            {"source_url": "https://user:word@shop.example.vn/"},
            {"observed_date": "28/12/2026"},
            {"observed_date": "2027-01-01"},
            {"source_date": "2026-12-29"},
            {"seller_group": ""},
        ):
            with self.subTest(changed):
                self.assertEqual(len(self.errors(**changed)), 1)

    def test_rows_that_depend_on_each_other(self):
        self.write([{}, {"observation_id": "0"}])
        self.assertIn("trùng", str(observations.read_prices(self.folder).problems[0]))
        self.write([{}, {"collection": "calibration", "seller_group": "SHOP"}])
        problems = observations.read_prices(self.folder).problems
        self.assertEqual([problem.is_error for problem in problems], [True, False])
        self.write([{}, {"collection": "calibration", "ingredient_id": "SEA05"}])
        self.assertEqual(observations.read_prices(self.folder).problems, ())

    def test_yields(self):
        for changed, count in (
            ({}, 0),
            ({"value": "40"}, 1),
            ({"unit": "%"}, 1),
            ({"measure": "protein"}, 1),
            ({"species_match": "similar"}, 1),
        ):
            with self.subTest(changed):
                self.write(yields=[changed])
                table = observations.read_yields(self.folder, date(2026, 12, 28))
                self.assertEqual(sum(p.is_error for p in table.problems), count)

    def test_exit_status(self):
        def status():
            with contextlib.redirect_stdout(io.StringIO()):
                return validate_data.main(["--folder", str(self.folder)])

        self.assertEqual(status(), 1, "nothing to validate is not a success")
        self.write([{}], [{}])
        self.assertEqual(status(), 0)
        self.write([{"dish_ids": "khong-co"}], [{}])
        self.assertEqual(status(), 1)

    def test_only_comparable_independent_rows_are_used(self):
        site = "https://haisanbiendong.vn/ghe"  # where the sample price comes from
        self.write(
            [
                {"seller_group": "a"},
                {"seller_group": "a", "price_vnd": "350000", "price_per_kg": "700000"},
                {"seller_group": "b", "source_url": site},
                {"seller_group": "c", "form": "cooked"},
                {"seller_group": "d", "ingredient_id": "SEA99"},
                {"seller_group": "e", "evidence_level": "snippet"},
                {"seller_group": "f", "price_type": "wholesale"},
                {"seller_group": "g", "collection": "calibration"},
                {"seller_group": "h", "note": "KHÔNG TÍNH: không rõ đơn vị"},
                {"seller_group": "i", "form": "cooked", "ingredient_id": "SEA04"},
            ]
        )
        result = input_data.measure_prices(self.folder)
        used = {dish["id"]: dish for dish in result["dishes"]}
        self.assertEqual(set(used), {"ghe", "ghe (hấp sẵn)"})
        self.assertEqual((used["ghe"]["observed"], used["ghe"]["sources"]), (650000, 1))
        self.assertEqual(used["ghe"]["catalogue"], 769000)
        self.assertEqual(sum(result["left_out"].values()), 6)
        self.assertEqual(result["overall"]["status"], "NOT MEASURABLE")

    def test_rows_marked_as_not_counted_never_enter_a_metric(self):
        marks = ("KHÔNG TÍNH: không có đơn vị", "SNIPPET, KHÔNG TÍNH LÀ NGUỒN", "SNIPPET: 403")
        marked = [{"note": note, "seller_group": str(n)} for n, note in enumerate(marks)]
        self.write(marked, [{"note": note} for note in marks])
        for measure in (input_data.measure_prices, input_data.measure_yields):
            result = measure(self.folder)
            self.assertEqual(result["dishes"], [])
            self.assertEqual(result["overall"]["n_observations"], 0)
            self.assertEqual(result["rows"]["excluded_by_note"], 3)
            self.assertIn("vegetable", result["groups_without_any_holdout"])
            self.assertEqual(result["groups_with_holdout_but_nothing_comparable"], ["crustacean"])
        self.write([*marked, {"note": "Hết hàng lúc xem"}], [{}])
        self.assertEqual(len(input_data.measure_prices(self.folder)["dishes"]), 1)

    def test_salmon_slices_are_not_compared_with_a_whole_fillet(self):
        salmon = {"dish_ids": "ca-hoi", "price_vnd": "1", "quantity": "1", "unit": "kg"}
        self.write(
            [
                {**salmon, "ingredient_id": "FIS01", "form": "cut", "price_per_kg": "1"},
                {**salmon, "ingredient_id": "FIS02", "form": "fillet", "price_per_kg": "1"},
            ]
        )
        (salmon,) = input_data.measure_prices(self.folder)["dishes"]
        self.assertEqual(salmon["observations"], 1)

    def test_missing_empty_and_broken_files(self):
        for content in (None, "", "a,b\n1,2\n", b"\xff\xfe"):
            if content is not None:
                raw = content if isinstance(content, bytes) else content.encode()
                (self.folder / observations.PRICES_FILE).write_bytes(raw)
            result = input_data.measure_prices(self.folder)
            self.assertEqual(result["overall"]["status"], "NOT MEASURABLE")
            self.assertEqual(input_data.measure_yields(self.folder)["dishes"], [])


class SensitivityAndReport(unittest.TestCase):
    def test_changes_move_the_input_they_name(self):
        dish = menu_of("premium")[0][0]
        self.assertEqual(sensitivity.dearer(dish, 10).price.price_per_kg, 657800)
        self.assertAlmostEqual(sensitivity.heavier(dish, -30).portion_g, 26.6)
        share = dish.edible_ratio
        self.assertAlmostEqual(sensitivity.meatier(dish, -30).edible_ratio, share * 0.7)
        self.assertLessEqual(
            sensitivity.meatier(replace(dish, edible_ratio=0.9), 30).edible_ratio, 1
        )

    def test_a_yes_that_would_lose_money_is_counted(self):
        case, _ = next(iter(algorithm.demo_cases()))
        before = Evaluator().evaluate(case.dishes, 1000, case.profile)
        after = replace(before, value=replace(before.value, base=999.0))
        effect = sensitivity.Effect()
        effect.add(-10, before, after)
        effect.add(-10, before, before)
        self.assertTrue(before.verdict.is_favourable)
        report = effect.report()
        self.assertEqual(report["favourable_trials"], 2)
        self.assertEqual(report["favourable_but_below_ticket"], 1)

    def test_the_report_never_merges_the_parts(self):
        one_case, menus = list(algorithm.demo_cases())[:1], list(allergy.small_menus(1))
        with (
            tempfile.TemporaryDirectory() as folder,
            mock.patch.object(run, "QUICK", (2, 1, 3, 2)),
            mock.patch.object(sensitivity, "demo_cases", lambda: one_case),
            mock.patch.object(allergy, "small_menus", lambda size: menus),
            contextlib.redirect_stdout(io.StringIO()) as printed,
        ):
            path = Path(folder) / "result.json"
            self.assertEqual(run.main(["--json", str(path), "--data", folder]), 0)
            result = json.loads(path.read_text("utf-8"))
        parts = {"1_algorithm", "2_verdicts", "3_allergy_filter", "4_input_data", "5_real_world"}
        self.assertLessEqual({*parts, "seed", "policy", "sensitivity"}, result.keys())
        self.assertFalse({"accuracy", "score", "overall"} & result.keys())
        self.assertEqual(result["5_real_world"]["status"], "NOT MEASURABLE")
        self.assertEqual(result["policy"]["group_cap_g"], 250)
        self.assertIn("NOT MEASURABLE", printed.getvalue())
        self.assertIn("KHÔNG phải độ chính xác", printed.getvalue())


if __name__ == "__main__":
    unittest.main()
