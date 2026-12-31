"""The engine against the research vectors and the numbers of the frozen prototype."""

import unittest
from fractions import Fraction

from smart_buffet.modules.optimizer.engine.domain.policy import (
    DEFAULT_POLICY,
    EatingStyle,
    Scenario,
)
from smart_buffet.modules.optimizer.engine.use_cases.comparison import (
    ComparisonOutcome,
    compare,
    larger_margin,
)
from smart_buffet.modules.optimizer.engine.use_cases.eligibility import Eligibility
from smart_buffet.modules.optimizer.engine.use_cases.evaluation import (
    DataGap,
    Evaluator,
    MealAssumptions,
    ValueRange,
    Verdict,
    break_even_of,
    first_break_even_of,
    sensitivity_of,
)
from smart_buffet.modules.optimizer.engine.use_cases.portions import portion_of, round_to_step
from smart_buffet.modules.optimizer.presentation import VERDICTS
from smart_buffet.shared.errors import ValidationError
from smart_buffet.shared.models import (
    AllergenGroup,
    Dish,
    DishGroup,
    PriceReference,
    Provenance,
    TicketTier,
)
from tests.support import (
    DECLARED,
    NOT_ASKED,
    SAMPLE,
    VECTORS,
    diner,
    fixture_dishes,
    menu_of,
    rounded,
)

MAX, BALANCED = EatingStyle.MAX_VALUE, EatingStyle.BALANCED
EVALUATOR = Evaluator()
LETTERS = {
    "A": Eligibility.ELIGIBLE,
    "B": Eligibility.UNVERIFIED,
    "U": Eligibility.MISSING_DATA,
    "K": Eligibility.UNANSWERED,
}


def evaluate_vector(vector):
    given = vector["input"]
    dishes, avoided = (), frozenset()
    if given["menu"] != "rỗng":
        dishes, avoided, _ = fixture_dishes("case_study_9", given["patch"])
    return EVALUATOR.evaluate(
        dishes,
        given["paid_price_vnd"],
        diner(given["capacity_g"], DECLARED, avoided_dish_ids=avoided),
        MAX,
        MealAssumptions(max_portions=given.get("max_portions_override")),
    )


class VerdictVectors(unittest.TestCase):
    def test_verdict_vectors(self):
        vectors = [v for v in VECTORS.values() if v["category"] in ("verdict", "rule_gap")]
        self.assertEqual(len(vectors), 22)
        for vector in vectors:
            with self.subTest(vector["id"], title=vector["title"]):
                expected, result = vector["expected"], evaluate_vector(vector)
                # Like the prototype, the engine applies proposal L2 to unanswered dishes.
                key = "proposed_verdict" if vector["id"] == "TV-43" else "verdict"
                self.assertEqual(VERDICTS[result.verdict], expected[key])
                if "ceiling_vnd" in expected:
                    self.assertEqual(rounded(result.value), list(expected["ceiling_vnd"].values()))
                    self.assertEqual(result.passed, expected["scenarios_passed"])
                if "counts" in expected:
                    counts = {k: len(result.menu.dishes(v)) for k, v in LETTERS.items()}
                    self.assertEqual(counts, expected["counts"])
                if result.is_conclusive and "near_threshold" in expected:
                    self.assertEqual(result.near_threshold, expected["near_threshold"])

    def test_missing_data_reason(self):
        gaps = {
            "TV-32": (DataGap.EMPTY_MENU,),
            "TV-34": (DataGap.ALLERGENS_UNVERIFIED,),
            "TV-38": (DataGap.TOO_FEW_VALUED_DISHES,),
            "TV-40": (DataGap.CAPACITY_NOT_FILLED,),
            "TV-43": (DataGap.ALLERGENS_UNANSWERED,),
        }
        for vector_id, expected in gaps.items():
            with self.subTest(vector_id):
                self.assertEqual(evaluate_vector(VECTORS[vector_id]).gaps, expected)

    def test_uncounted_dishes_are_reported_even_when_worth_it(self):
        self.assertEqual(len(evaluate_vector(VECTORS["TV-41"]).uncounted), 4)


class NumberVectors(unittest.TestCase):
    def test_rounding_tv20_tv21(self):
        given = VECTORS["TV-20"]
        self.assertEqual(
            [round_to_step(Fraction(str(g)), 5) for g in given["input"]["edible_g_raw"]],
            given["expected"]["edible_g"],
        )
        self.assertEqual(
            round_to_step(Fraction(2), 5), VECTORS["TV-21"]["expected"]["edible_g_proposed_L4"]
        )

    def portion(self, price, portion_g, ratio):
        reference = PriceReference(price, Provenance.USER)
        dish = Dish("d", "D", DishGroup.FISH, reference, portion_g, edible_ratio=ratio)
        return portion_of(dish, Scenario.BASE, DEFAULT_POLICY)

    def test_rounding_has_no_binary_noise(self):
        # Finding 11: in floats 187.5 * 0.28 falls just below 52.5 and would give 50.
        self.assertEqual(self.portion(1, 187.5, 0.28).edible_g, 55)

    def test_portion_tv22(self):
        portion = self.portion(769000, 125, 0.35)
        self.assertEqual((portion.value, portion.edible_g), (96125, 45))

    def test_prices_tv23_to_tv25(self):
        holiday = TicketTier("t", "T", 625000, (), surcharge_percent=10, tax_percent=8)
        self.assertEqual(holiday.payable_price, 742500)
        self.assertEqual(TicketTier("t", "T", 1, (), tax_percent=8).list_price_for(793275), 734513)
        with self.assertRaises(ValidationError):
            TicketTier("t", "T", 0, ())

    def test_break_even_tv46_tv47(self):
        dishes, _, _ = fixture_dishes("case_study_9")
        result = EVALUATOR.evaluate(dishes, 675000, diner(), MAX)
        even = result.break_even
        self.assertEqual((even.low, even.base, even.high), (None, 360, 180))
        self.assertEqual(round(result.curve.at(360).base), 677175)

        others = tuple(d for d in dishes if d.group is not DishGroup.CRUSTACEAN)
        result = EVALUATOR.evaluate(others, 675000, diner(), MAX)
        self.assertIsNone(result.break_even.base)
        self.assertEqual(round(result.curve.at(900).base), 487107)

    def test_break_even_ignores_a_value_that_drops_again(self):
        self.assertEqual(break_even_of([0, 10, 5, 10, 11], 10, 5), 15)
        self.assertIsNone(break_even_of([0, 10, 5], 10, 5))

    def test_first_break_even(self):  # D-48
        self.assertEqual(first_break_even_of([0, 10, 5, 10, 11], 10, 5), 5)
        self.assertIsNone(first_break_even_of([0, 1], 10, 5))
        for style in EatingStyle:
            result = EVALUATOR.evaluate(*menu_of("premium"), diner(), style)
            for first, stable in zip(
                (result.first_break_even.low, result.first_break_even.base),
                (result.break_even.low, result.break_even.base),
                strict=True,
            ):
                if style is MAX:
                    self.assertEqual(first, stable)
                elif stable is not None:
                    self.assertLessEqual(first, stable)

    def test_sensitivity_tv48_tv49(self):
        dishes, _, _ = fixture_dishes("case_study_9")
        change = EVALUATOR.evaluate(dishes, 675000, diner(), MAX).sensitivity
        self.assertEqual(round(change.down_percent, 1), -14.9)
        self.assertEqual(round(change.up_percent, 1), 58.4)
        self.assertIs(change.down_to, Verdict.LEANING_NOT_WORTH_IT)
        self.assertIs(change.up_to, Verdict.WORTH_IT)
        nothing = sensitivity_of(ValueRange(0, 0, 0), 675000)
        self.assertEqual((nothing.down_percent, nothing.up_percent), (None, None))

    def test_sensitivity_when_only_the_low_scenario_passes(self):
        # Huge portions: only the cautious, smaller portion fits. Must not divide by zero.
        change = sensitivity_of(ValueRange(219375, 0, 0), 200000)
        self.assertLess(change.down_percent, 0)
        self.assertIsNone(change.up_percent)

    def test_sensitivity_when_two_scenarios_cross_together(self):
        change = sensitivity_of(ValueRange(75000, 75000, 140625), 70000)
        self.assertIs(change.down_to, Verdict.LEANING_NOT_WORTH_IT)
        change = sensitivity_of(ValueRange(75000, 75000, 140625), 80000)
        self.assertIs(change.up_to, Verdict.WORTH_IT)

    def test_bad_engine_input(self):
        dishes, _ = menu_of("premium")
        for price in (0, True, 0.5, float("nan"), 10**400):
            with self.subTest(price), self.assertRaises(ValidationError):
                EVALUATOR.evaluate(dishes, price, diner())
        with self.assertRaises(ValidationError):
            EVALUATOR.evaluate((dishes[0], dishes[0]), 1, diner())

    def test_imposing_a_dish_keeps_the_vegetable_minimum(self):
        def dish(name, group, price, grams):
            return Dish(name, name, group, PriceReference(price, Provenance.USER), grams)

        dishes = (
            dish("rau", DishGroup.VEGETABLE, 40000, 80),
            dish("thit", DishGroup.MEAT, 600000, 100),
        )
        result = EVALUATOR.evaluate(dishes, 100000, diner(150), BALANCED)
        self.assertEqual([i.dish.id for i in result.items], ["rau"])
        self.assertIsNone(EVALUATOR.value_change_if_included(result, dishes[1]))
        with self.assertRaises(ValueError):
            EVALUATOR.value_change_if_included(result, SAMPLE.dish("ghe"))

    def test_modes_tv50(self):
        nine, _, stars = fixture_dishes("case_study_9")
        vegetables, _, more = fixture_dishes("vegetables_2")
        person = diner(stars={**stars, **more})
        for style in EatingStyle:
            with self.subTest(style):
                result = EVALUATOR.evaluate(nine + vegetables, 675000, person, style)
                expected = VECTORS["TV-50"]["expected"][style.value]
                self.assertEqual(round(result.value.base), expected["retail_value_vnd"])
                self.assertEqual(round(result.margin), expected["difference_vs_paid_vnd"])
                self.assertAlmostEqual(sum(i.value for i in result.items), result.value.base)

    def test_compare_tv51(self):
        first, second = VECTORS["TV-51"]["expected"]["margins_vnd"]
        self.assertIs(larger_margin(first, second), ComparisonOutcome.FIRST)


class StyleVerdicts(unittest.TestCase):
    """D-46. Expected numbers come from prototypes/qa/selftest.html."""

    def setUp(self):
        ids = "tom-su ghe cua hau oc-huong ngao muc ca-hoi suon-heo rau-muong rau-cu"
        self.eleven = tuple(SAMPLE.dish(i) for i in ids.split())

    def evaluate(self, style=BALANCED, price=675000, capacity=450, dishes=None, **assumptions):
        return EVALUATOR.evaluate(
            self.eleven if dishes is None else dishes,
            price,
            diner(capacity),
            style,
            MealAssumptions(**assumptions),
        )

    def test_styles_can_disagree(self):
        self.assertIs(self.evaluate(MAX).verdict, Verdict.LEANING_WORTH_IT)
        balanced = self.evaluate()
        self.assertIs(balanced.verdict, Verdict.LEANING_NOT_WORTH_IT)
        self.assertEqual(rounded(balanced.value), [292475, 635104, 1190820])
        even, change = balanced.break_even, balanced.sensitivity
        self.assertEqual((even.low, even.base, even.high), (None, 495, 290))
        self.assertEqual(balanced.first_break_even.base, 470)
        self.assertEqual(round(change.down_percent, 1), -43.3)
        self.assertEqual(round(change.up_percent, 1), 6.3)

    def test_other_prices(self):
        self.assertIs(self.evaluate(MAX, 420000).verdict, Verdict.WORTH_IT)
        self.assertIs(self.evaluate(BALANCED, 420000).verdict, Verdict.LEANING_WORTH_IT)
        self.assertIs(self.evaluate(MAX, 1200000).verdict, Verdict.LEANING_NOT_WORTH_IT)
        self.assertIs(self.evaluate(BALANCED, 1200000).verdict, Verdict.NOT_WORTH_IT)
        self.assertTrue(self.evaluate(price=650000).near_threshold)

    def test_balanced_value_can_touch_the_price_and_drop(self):
        capacities = (465, 470, 480, 485, 490, 495, 500)
        passed = [self.evaluate(capacity=grams).passed for grams in capacities]
        self.assertEqual(passed, [1, 2, 1, 2, 1, 2, 2])

    def test_assumptions(self):
        self.assertEqual(rounded(self.evaluate(max_portions=1).value), [195365, 406448, 762090])
        self.assertEqual(rounded(self.evaluate(precooked=True).value), [197720, 402379, 754461])

    def test_no_vegetables_gives_up_the_minimum_and_says_so(self):
        result = self.evaluate(dishes=self.eleven[:9])
        self.assertEqual(round(result.value.base), 723148)
        self.assertTrue(result.vegetable_floor_missed)
        self.assertFalse(self.evaluate().vegetable_floor_missed)

    def test_a_dishs_own_limit_beats_the_assumption(self):
        dishes, _, _ = fixture_dishes("case_study_9")  # each dish says at most 3
        usual = EVALUATOR.evaluate(dishes, 675000, diner(), MAX)
        many = EVALUATOR.evaluate(dishes, 675000, diner(), MAX, MealAssumptions(max_portions=9))
        self.assertEqual(usual.value, many.value)

    def test_demo_combinations(self):
        people = (diner(450), diner(450, AllergenGroup.CRUSTACEANS), diner(300))
        no, leaning_no = Verdict.NOT_WORTH_IT, Verdict.LEANING_NOT_WORTH_IT
        leaning_yes = Verdict.LEANING_WORTH_IT
        expected = {
            MAX: [leaning_no, leaning_yes, no, leaning_no, no, leaning_no],
            BALANCED: [no, leaning_no, no, leaning_no, no, leaning_no],
        }
        for style, verdicts in expected.items():
            got = [
                EVALUATOR.evaluate(*menu_of(tier), person, style).verdict
                for person in people
                for tier in ("standard", "premium")
            ]
            self.assertEqual(got, verdicts, style)

    def test_invariants_on_every_demo_menu(self):
        for tier in ("standard", "premium"):
            dishes, price = menu_of(tier)
            best = EVALUATOR.evaluate(dishes, price, diner(), MAX).curve.base
            self.assertEqual(list(best), sorted(best))
            for style in EatingStyle:
                result = EVALUATOR.evaluate(dishes, price, diner(), style)
                curve = result.curve
                for low, base, high, top in zip(
                    curve.low, curve.base, curve.high, best, strict=True
                ):
                    self.assertLessEqual(low, base + 1e-6)
                    self.assertLessEqual(base, high + 1e-6)
                    self.assertLessEqual(base, top + 1e-6)
                self.assertLessEqual(result.edible_g, 450)
                per_group = {}
                for item in result.items:
                    self.assertLessEqual(item.portions, 3)
                    group = item.dish.group
                    per_group[group] = per_group.get(group, 0) + item.edible_g
                self.assertLessEqual(max(per_group.values()), 250)


class Comparing(unittest.TestCase):
    def compare(self, person, style=MAX, restaurant=SAMPLE):
        first, second = (
            EVALUATOR.evaluate(*menu_of(tier, restaurant), person, style)
            for tier in ("standard", "premium")
        )
        return compare(first, second).outcome

    def test_outcomes(self):
        allergic = diner(450, AllergenGroup.CRUSTACEANS)
        self.assertIs(self.compare(diner()), ComparisonOutcome.SECOND)
        self.assertIs(self.compare(diner(), BALANCED), ComparisonOutcome.NEITHER)
        self.assertIs(self.compare(allergic), ComparisonOutcome.NEITHER)
        unknown = self.compare(allergic, restaurant=NOT_ASKED)
        self.assertIs(unknown, ComparisonOutcome.INSUFFICIENT_DATA)

    def test_margin_decides_not_value(self):
        cheap = EVALUATOR.evaluate(menu_of("standard")[0], 100000, diner())
        rich = EVALUATOR.evaluate(*menu_of("premium"), diner())
        self.assertLess(cheap.value.base, rich.value.base)
        self.assertIs(compare(cheap, rich).outcome, ComparisonOutcome.FIRST)
        self.assertIs(compare(rich, cheap).outcome, ComparisonOutcome.SECOND)

    def test_different_diners_are_not_comparable(self):
        dishes, price = menu_of("premium")
        one = EVALUATOR.evaluate(dishes, price, diner(450))
        other = EVALUATOR.evaluate(dishes, price, diner(300))
        with self.assertRaises(ValueError):
            compare(one, other)
