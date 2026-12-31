"""D-16: an unverified dish never reaches a diner who declared that allergen."""

import io
import logging
import random
import unittest
from contextlib import redirect_stdout
from itertools import combinations

from smart_buffet.cli import main
from smart_buffet.modules.menu.memory import InMemoryRestaurants
from smart_buffet.modules.menu.service import MenuEditor
from smart_buffet.modules.optimizer.engine.domain.policy import EatingStyle
from smart_buffet.modules.optimizer.engine.domain.profile import DinerProfile
from smart_buffet.modules.optimizer.engine.use_cases.eligibility import (
    Eligibility,
    ExclusionReason,
    classify,
)
from smart_buffet.modules.optimizer.engine.use_cases.evaluation import DataGap, Evaluator, Verdict
from smart_buffet.modules.optimizer.engine.use_cases.questions import (
    Priority,
    QuestionTopic,
    questions_for,
)
from smart_buffet.modules.optimizer.presentation import advice_text
from smart_buffet.modules.optimizer.service import TicketAdvisor, TicketRequest
from smart_buffet.shared.errors import ValidationError
from smart_buffet.shared.models import (
    ALLERGEN_OF_GROUP,
    AllergenGroup,
    AllergenStatus,
    Dish,
    DishGroup,
    PriceReference,
    Provenance,
)
from tests.support import CATALOG, NOT_ASKED, SAMPLE, diner, menu_of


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

    def test_the_group_itself_wins_over_a_recorded_answer(self):
        for group, allergen in ALLERGEN_OF_GROUP.items():
            dish = Dish("x", "X", group, allergens={allergen: AllergenStatus.NOT_REPORTED})
            status = classify(dish, diner(450, allergen))
            self.assertIs(status.eligibility, Eligibility.EXCLUDED, group)
            self.assertIs(status.reason, ExclusionReason.CONTAINS_ALLERGEN)

    def test_only_the_unanswered_allergen_is_reported_as_unanswered(self):
        milk, nuts = AllergenGroup.MILK, AllergenGroup.NUTS
        dish = SAMPLE.dish("com-rang").without_answers()
        dish = dish.with_allergen(milk, AllergenStatus.UNANSWERED)
        self.assertEqual(classify(dish, diner(450, milk, nuts)).allergens, (milk,))

    def test_a_known_allergen_wins_over_missing_data(self):
        allergens = {AllergenGroup.CRUSTACEANS: AllergenStatus.CONTAINS}
        dish = Dish("x", "X", DishGroup.STARCH, allergens=allergens)
        status = classify(dish, diner(450, AllergenGroup.CRUSTACEANS)).eligibility
        self.assertIs(status, Eligibility.EXCLUDED)


class NoStyleSuggestsAnUnverifiedDish(unittest.TestCase):
    def check(self, dishes, price, person):
        """Every public number must be what a menu of answered dishes alone would give."""
        answered = [
            dish
            for dish in dishes
            if all(
                dish.allergen_status(group) is AllergenStatus.NOT_REPORTED
                for group in person.allergens
            )
        ]
        for style in EatingStyle:
            result = Evaluator().evaluate(dishes, price, person, style)
            alone = Evaluator().evaluate(answered, price, person, style)
            for name in ("items", "value", "curve", "break_even", "first_break_even"):
                self.assertEqual(getattr(result, name), getattr(alone, name), name)
            # Like the verdict itself, the verdict after a price change may only turn into
            # "insufficient data" because of unverified dishes, never into another one. A
            # percentage may then be left out, but never replaced by one those dishes decide.
            change, expected = result.sensitivity, alone.sensitivity
            for percent, to, plain_percent, plain_to in (
                (change.down_percent, change.down_to, expected.down_percent, expected.down_to),
                (change.up_percent, change.up_to, expected.up_percent, expected.up_to),
            ):
                self.assertIn(to, (plain_to, Verdict.INSUFFICIENT_DATA))
                if percent is not None or to is not Verdict.INSUFFICIENT_DATA:
                    self.assertEqual(percent, plain_percent)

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

    def passed_with_all(self, result):
        dishes = result.menu.dishes(Eligibility.ELIGIBLE, Eligibility.UNVERIFIED)
        value = Evaluator().value_range(dishes, result.profile, result.style, result.assumptions)
        return value.passed(result.price)

    def test_the_dish_that_blocks_the_verdict_is_asked_about_first(self):
        # The meat reaches the price in the high scenario only: its base value says nothing.
        def dish(name, group, price, grams, **answers):
            return Dish(name, name, group, PriceReference(price, Provenance.USER), grams, **answers)

        asked = {AllergenGroup.CRUSTACEANS: AllergenStatus.NOT_REPORTED}
        dishes = (
            dish("ca", DishGroup.FISH, 500000, 50, allergens=asked),
            dish("thit", DishGroup.MEAT, 600000, 100),
        )
        person = diner(450, AllergenGroup.CRUSTACEANS)
        result = Evaluator().evaluate(dishes, 200000, person, EatingStyle.MAX_VALUE)
        self.assertEqual(self.passed_with_all(result), 1)
        self.assertEqual(result.gaps, (DataGap.ALLERGENS_UNVERIFIED,))
        first = questions_for(result, Evaluator())[0]
        self.assertEqual((first.priority, first.dishes), (Priority.HIGH, (dishes[1],)))


class EachUnverifiedDish(unittest.TestCase):
    """D-51: every unverified dish is tried on its own, and the most decisive is asked first."""

    def passed_with(self, result, dish):
        usable = result.menu.dishes(Eligibility.ELIGIBLE)
        value = Evaluator().value_range(
            (*usable, dish), result.profile, result.style, result.assumptions
        )
        return value.passed(result.price)

    def test_one_dish_alone_can_block_a_verdict(self):
        # Adding both dishes changes nothing, but the beef alone would reach the price.
        def dish(name, price):
            return Dish(name, name, DishGroup.MEAT, PriceReference(price, Provenance.USER), 100)

        dishes = (dish("bo", 1000000), dish("ga", 620000))
        person = diner(150, AllergenGroup.MILK, stars={"ga": 5})
        result = Evaluator().evaluate(dishes, 120000, person, EatingStyle.PERSONALIZED)
        self.assertEqual(result.gaps, (DataGap.ALLERGENS_UNVERIFIED,))
        self.assertEqual(questions_for(result, Evaluator())[0].dishes, (dishes[0],))

    def test_no_single_answer_can_overturn_a_verdict(self):
        rng = random.Random(51)
        dishes, _ = menu_of("premium")
        blocked = 0
        for _ in range(60):
            menu = [
                dish.without_answers().with_allergen(
                    AllergenGroup.MILK,
                    rng.choice([AllergenStatus.NOT_REPORTED, AllergenStatus.UNVERIFIED]),
                )
                for dish in rng.sample(dishes, 12)
            ]
            person = diner(rng.choice([150, 300, 450]), AllergenGroup.MILK)
            price = rng.randrange(100000, 700000, 1000)
            for style in EatingStyle:
                result = Evaluator().evaluate(menu, price, person, style)
                moves = {
                    dish.id: abs(self.passed_with(result, dish) - result.passed)
                    for dish in result.menu.dishes(Eligibility.UNVERIFIED)
                }
                if result.is_conclusive:
                    self.assertFalse(any(moves.values()))
                elif any(moves.values()):
                    blocked += 1
                    first = questions_for(result, Evaluator())[0]
                    self.assertIs(first.topic, QuestionTopic.ALLERGENS)
                    self.assertEqual(moves[first.dishes[0].id], max(moves.values()))
        self.assertGreater(blocked, 10)

    def test_the_order_is_recomputed_after_every_answer(self):
        restaurants = InMemoryRestaurants(CATALOG.restaurants)
        advisor, editor = TicketAdvisor(restaurants), MenuEditor(restaurants)
        allergen = AllergenGroup.CRUSTACEANS
        request = TicketRequest("chua-hoi", "premium", diner(450, allergen))
        asked = []
        while not (advice := advisor.advise(request)).evaluation.is_conclusive:
            question = advice.questions[0]
            self.assertIs(question.priority, Priority.HIGH)
            self.assertIs(question.topic, QuestionTopic.ALLERGENS)
            dish = question.dishes[0]
            self.assertNotIn(dish.id, asked)
            asked.append(dish.id)
            editor.record_allergen_answer(
                "chua-hoi", dish.id, allergen, AllergenStatus.NOT_REPORTED
            )
        self.assertGreater(len(asked), 1)
        self.assertLess(len(asked), 20, "a verdict must not need an answer for every dish")

    def test_five_stars_do_not_open_the_gate(self):
        stars = {dish.id: 5 for dish in NOT_ASKED.dishes}
        person = diner(450, AllergenGroup.CRUSTACEANS, stars=stars)
        result = Evaluator().evaluate(
            *menu_of("premium", NOT_ASKED), person, EatingStyle.PERSONALIZED
        )
        self.assertEqual(result.items, ())


class Privacy(unittest.TestCase):
    def test_profile_repr_and_errors_hide_health_data(self):
        person = DinerProfile(450, frozenset({AllergenGroup.PEANUTS}), frozenset({"ghe"}))
        self.assertNotIn("450", repr(person))
        self.assertNotIn("peanuts", repr(person))
        self.assertNotIn("ghe", repr(person))
        evaluation = Evaluator().evaluate(*menu_of("premium"), person)
        self.assertNotIn("allergen", repr(evaluation))
        # What a dish contains is public; that this diner asked about it is not.
        nobody = Evaluator().evaluate(*menu_of("premium"), diner())
        self.assertEqual(repr(evaluation.menu), repr(nobody.menu))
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
