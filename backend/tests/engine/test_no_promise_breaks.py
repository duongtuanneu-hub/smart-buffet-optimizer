"""A verdict and its sensitivity must hold whatever an uncertain dish turns out to be (D-59)."""

import random
import unittest

from smart_buffet.modules.optimizer.engine.domain.policy import EatingStyle
from smart_buffet.modules.optimizer.engine.use_cases.eligibility import Eligibility
from smart_buffet.modules.optimizer.engine.use_cases.evaluation import (
    DataGap,
    Evaluator,
    MealAssumptions,
    Verdict,
)
from smart_buffet.shared.models import (
    AllergenGroup,
    AllergenStatus,
    Dish,
    DishGroup,
    PriceReference,
    Provenance,
)
from tests.support import diner, menu_of

MILK = AllergenGroup.MILK
FREE, CONTAINS = AllergenStatus.NOT_REPORTED, AllergenStatus.CONTAINS
UNKNOWN, UNVERIFIED = AllergenStatus.UNANSWERED, AllergenStatus.UNVERIFIED


def dish(name, group, price, grams, status=UNVERIFIED):
    reference = PriceReference(price, Provenance.USER)
    return Dish(name, name, group, reference, grams, allergens={MILK: status})


class Sensitivity(unittest.TestCase):
    def test_no_percentage_when_the_verdict_gives_way_earlier(self):
        dishes = (
            dish("bo", DishGroup.MEAT, 1_000_000, 100, FREE),
            dish("rau", DishGroup.VEGETABLE, 200_000, 50),
        )
        result = Evaluator().evaluate(dishes, 240_000, diner(300, MILK), EatingStyle.MAX_VALUE)
        self.assertTrue(result.is_conclusive)
        self.assertIsNone(result.sensitivity.up_percent)
        self.assertIs(result.sensitivity.up_to, Verdict.INSUFFICIENT_DATA)

    def test_nothing_changes_before_a_stated_percentage(self):
        rng = random.Random(59)
        dishes, _ = menu_of("premium")
        stated = left_out = 0
        for _ in range(80):
            menu = [
                d.without_answers().with_allergen(
                    MILK, rng.choice([FREE, FREE, UNVERIFIED, UNKNOWN])
                )
                for d in rng.sample(dishes, 9)
            ]
            person, price = diner(300, MILK), rng.randrange(60_000, 400_000, 1000)
            for style in EatingStyle:
                result = Evaluator().evaluate(menu, price, person, style)
                if not result.is_conclusive:
                    continue
                change = result.sensitivity
                for percent, to in (
                    (change.down_percent, change.down_to),
                    (change.up_percent, change.up_to),
                ):
                    if percent is None:
                        left_out += to is not None
                        continue
                    stated += 1
                    edge = price / (1 + percent / 100)
                    for share in (0.25, 0.5, 0.75, 0.95):
                        between = round(price + (edge - price) * share)
                        if abs(between - edge) < 2:
                            continue
                        again = Evaluator().evaluate(menu, between, person, style)
                        self.assertIs(again.verdict, result.verdict)
        self.assertGreater(stated, 30)
        self.assertGreater(left_out, 3)


class Range(unittest.TestCase):
    def test_a_loss_is_never_called_worth_it(self):
        """The steak fits under the group cap in the low scenario only."""
        dishes = (
            Dish("bo", "bo", DishGroup.MEAT, PriceReference(1_000_000, Provenance.USER), 300),
            Dish("com", "com", DishGroup.STARCH, PriceReference(180_000, Provenance.USER), 150),
            Dish("rau", "rau", DishGroup.VEGETABLE, PriceReference(300_000, Provenance.USER), 180),
        )
        result = Evaluator().evaluate(
            dishes, 140_000, diner(), EatingStyle.MAX_VALUE, MealAssumptions(max_portions=1)
        )
        self.assertLess(result.margin, 0)
        self.assertFalse(result.verdict.is_favourable)

    def test_the_verdict_agrees_with_the_margin_on_any_menu(self):
        rng = random.Random(18)
        upside_down = 0
        for _ in range(150):
            menu = [
                dish(str(n), rng.choice(list(DishGroup)), rng.randrange(20_000, 900_000), g, FREE)
                for n, g in enumerate(rng.choices(range(40, 340), k=6))
            ]
            person, price = diner(rng.choice([150, 300, 450])), rng.randrange(30_000, 300_000, 1000)
            for style in EatingStyle:
                result = Evaluator().evaluate(menu, price, person, style)
                for value in map(result.curve.at, range(0, 450, 50)):
                    self.assertLessEqual(value.low, value.base)
                    self.assertLessEqual(value.base, value.high)
                    upside_down += value.low == value.base > 0
                if result.is_conclusive:
                    self.assertEqual(result.verdict.is_favourable, result.margin >= -1e-6)
        self.assertGreater(upside_down, 20, "the unusual case must occur")


class ThinData(unittest.TestCase):
    def menu(self):
        priced = [
            dish("bo", DishGroup.MEAT, 100_000, 80, FREE),
            dish("ga", DishGroup.VEGETABLE, 50_000, 80, FREE),
            dish("com", DishGroup.STARCH, 20_000, 80, FREE),
            *(dish(f"u{n}", DishGroup.DIMSUM, 1000, 20) for n in range(4)),
        ]
        weightless = [
            Dish(f"m{n}", f"m{n}", DishGroup.MEAT, PriceReference(1000, Provenance.USER))
            for n in range(3)
        ]
        return [*priced, *weightless]

    def test_a_verdict_waits_for_answers_that_could_leave_too_little_data(self):
        result = Evaluator().evaluate(self.menu(), 900_000, diner(450, MILK))
        self.assertIs(result.verdict, Verdict.INSUFFICIENT_DATA)
        self.assertEqual(result.gaps, (DataGap.ALLERGENS_UNVERIFIED,))

    def test_a_dish_nobody_could_answer_about_still_has_a_price(self):
        menu = [d.with_allergen(MILK, UNKNOWN) if d.id.startswith("u") else d for d in self.menu()]
        result = Evaluator().evaluate(menu, 900_000, diner(450, MILK))
        self.assertEqual(result.gaps, (DataGap.ALLERGENS_UNANSWERED,))

    def test_the_question_that_can_be_answered_is_named(self):
        """Two dishes nobody could answer about, but good news about the other two is enough."""
        menu = self.menu()
        menu = [
            *(d.with_allergen(MILK, UNKNOWN) if d.id in ("u0", "u1") else d for d in menu[:-1]),
            dish("canh", DishGroup.FISH, 1000, 80, FREE),
        ]
        result = Evaluator().evaluate(menu, 900_000, diner(450, MILK))
        self.assertEqual(result.gaps, (DataGap.ALLERGENS_UNVERIFIED,))

    def test_no_single_answer_leads_to_another_verdict(self):
        """It can still lead to "not enough data": pairs of dishes are not tried (D-59)."""
        rng = random.Random(7)
        dishes, _ = menu_of("premium")
        tried = 0
        for _ in range(150):
            menu = []
            for d in rng.sample(dishes, 10):
                d = d.without_answers().with_allergen(MILK, rng.choice([FREE, FREE, UNVERIFIED]))
                missing = rng.random() < 0.2
                menu.append(
                    Dish(d.id, d.name, d.group, d.price, None, allergens=d.allergens)
                    if missing
                    else d
                )
            person, price = diner(300, MILK), rng.randrange(60_000, 700_000, 1000)
            style = rng.choice(list(EatingStyle))
            result = Evaluator().evaluate(menu, price, person, style)
            if not result.is_conclusive:
                continue
            for asked in result.menu.dishes(Eligibility.UNVERIFIED):
                for answer in (FREE, CONTAINS, UNKNOWN):
                    after = Evaluator().evaluate(
                        [d.with_allergen(MILK, answer) if d.id == asked.id else d for d in menu],
                        price,
                        person,
                        style,
                    )
                    tried += 1
                    self.assertEqual(after.passed, result.passed)
                    self.assertIn(after.verdict, (result.verdict, Verdict.INSUFFICIENT_DATA))
                    self.assertNotIn(DataGap.TOO_FEW_VALUED_DISHES, after.gaps)
        self.assertGreater(tried, 50)


if __name__ == "__main__":
    unittest.main()
