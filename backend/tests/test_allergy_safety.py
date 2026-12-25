"""D-16: an unverified dish never reaches a diner who declared that allergen."""

import io
import logging
import random
import unittest
from contextlib import redirect_stdout
from itertools import combinations

from smart_buffet.application.advisor import TicketAdvisor, TicketRequest
from smart_buffet.cli import main
from smart_buffet.domain.errors import ValidationError
from smart_buffet.domain.models import (
    AllergenGroup,
    AllergenStatus,
    DinerProfile,
    Dish,
    DishGroup,
)
from smart_buffet.engine.eligibility import Eligibility, classify
from smart_buffet.engine.evaluation import DataGap, Evaluator, Verdict
from smart_buffet.engine.policy import EatingStyle
from smart_buffet.engine.questions import QuestionTopic
from smart_buffet.infrastructure.memory import InMemoryRestaurants
from smart_buffet.presentation import advice_text
from tests.support import CATALOG, SAMPLE, diner, menu_of


class Gate(unittest.TestCase):
    def test_silence_is_not_an_answer(self):
        dish = SAMPLE.dish("ca-hoi")
        for group in AllergenGroup:
            eligible = classify(dish, diner(450, group)).eligibility is Eligibility.ELIGIBLE
            answered = dish.allergens.get(group) is AllergenStatus.NOT_REPORTED
            self.assertEqual(eligible, answered, group)

    def test_every_declared_allergen_must_be_answered(self):
        milk, fish = AllergenGroup.MILK, AllergenGroup.FISH
        dish = SAMPLE.dish("com-rang").without_answers()
        dish = dish.with_allergen(milk, AllergenStatus.NOT_REPORTED)
        self.assertIs(classify(dish, diner(450, milk)).eligibility, Eligibility.ELIGIBLE)
        self.assertIs(classify(dish, diner(450, milk, fish)).eligibility, Eligibility.UNVERIFIED)

    def test_a_known_allergen_wins_over_missing_data(self):
        allergens = {AllergenGroup.CRUSTACEANS: AllergenStatus.CONTAINS}
        dish = Dish("x", "X", DishGroup.STARCH, allergens=allergens)
        status = classify(dish, diner(450, AllergenGroup.CRUSTACEANS)).eligibility
        self.assertIs(status, Eligibility.EXCLUDED)


class NoStyleSuggestsAnUnverifiedDish(unittest.TestCase):
    def check(self, dishes, price, person):
        for style in EatingStyle:
            for item in Evaluator().evaluate(dishes, price, person, style).items:
                for group in person.allergens:
                    self.assertIs(item.dish.allergen_status(group), AllergenStatus.NOT_REPORTED)

    def test_demo_menus(self):
        declared = [*combinations(AllergenGroup, 1), *combinations(list(AllergenGroup)[:7], 2)]
        for restaurant in CATALOG.restaurants:
            for tier in restaurant.tiers:
                for groups in declared:
                    self.check(restaurant.menu(tier), tier.payable_price, diner(450, *groups))

    def test_random_answers(self):
        rng = random.Random(16)
        dishes, price = menu_of("premium")
        answers = list(AllergenStatus)
        for _ in range(60):
            answered = [
                dish.without_answers()
                .with_allergen(AllergenGroup.MILK, rng.choice(answers))
                .with_allergen(AllergenGroup.NUTS, rng.choice(answers))
                for dish in dishes
            ]
            stars = {dish.id: 5 for dish in rng.sample(answered, 5)}
            person = diner(450, AllergenGroup.MILK, AllergenGroup.NUTS, stars=stars)
            self.check(answered, price, person)

    def test_an_answer_that_could_lower_the_verdict_blocks_it(self):
        # Balanced passes all three scenarios, yet verifying more dishes may bring it down.
        dishes, _ = menu_of("premium")
        person = diner(450, AllergenGroup.CRUSTACEANS)
        result = Evaluator().evaluate(dishes, 220000, person, EatingStyle.BALANCED)
        self.assertEqual(result.passed, 3)
        self.assertIs(result.verdict, Verdict.INSUFFICIENT_DATA)
        self.assertIn(DataGap.ALLERGENS_UNVERIFIED, result.gaps)


class Wording(unittest.TestCase):
    def advise(self, restaurant_id):
        advisor = TicketAdvisor(InMemoryRestaurants(CATALOG.restaurants))
        person = diner(450, AllergenGroup.CRUSTACEANS)
        return advisor.advise(TicketRequest(restaurant_id, "premium", person))

    def test_never_calls_a_dish_safe_and_always_reminds(self):
        for restaurant in CATALOG.restaurants:
            text = advice_text(self.advise(restaurant.id), explain=True)
            self.assertNotIn("an toàn", text.lower())
            self.assertIn("nhiễm chéo", text)

    def test_asks_about_the_most_decisive_dishes_first(self):
        questions = self.advise("chua-hoi").questions
        asked = [q.dishes[0].id for q in questions if q.topic is QuestionTopic.ALLERGENS]
        self.assertEqual(asked, ["oc-huong", "ca-hoi", "ngao"])


class Privacy(unittest.TestCase):
    def test_profile_repr_and_errors_hide_health_data(self):
        person = DinerProfile(450, frozenset({AllergenGroup.PEANUTS}), frozenset({"ghe"}))
        self.assertNotIn("peanuts", repr(person))
        self.assertNotIn("ghe", repr(person))
        evaluation = Evaluator().evaluate(*menu_of("premium"), person)
        self.assertNotIn("peanuts", repr(evaluation))
        with self.assertRaises(ValidationError) as caught:
            DinerProfile(450, frozenset({"secret-condition"}))
        self.assertNotIn("secret-condition", str(caught.exception))
        self.assertTrue(caught.exception.__suppress_context__)

    def test_logs_hold_no_profile(self):
        with self.assertLogs("smart_buffet", logging.INFO) as logs, redirect_stdout(io.StringIO()):
            self.assertEqual(main(["evaluate", "--allergen", "peanuts"]), 0)
        text = "\n".join(logs.output)
        self.assertIn("restaurant=mau", text)
        for secret in ("peanuts", "450", "worth"):
            self.assertNotIn(secret, text)
