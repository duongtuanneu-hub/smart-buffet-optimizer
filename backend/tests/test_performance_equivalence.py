"""The shortcuts of the engine give the same answers as solving every question from scratch.

`reference_plans` is a second solver, slow and written on purpose without anything from
`engine.solver` but its data types. Keep it that way: a shared bug would go unnoticed.
"""

import random
import unittest

from smart_buffet.modules.menu.memory import InMemoryRestaurants
from smart_buffet.modules.menu.models import Restaurant
from smart_buffet.modules.optimizer.engine.domain.policy import (
    DEFAULT_POLICY,
    EatingStyle,
    Scenario,
)
from smart_buffet.modules.optimizer.engine.use_cases.eligibility import Eligibility
from smart_buffet.modules.optimizer.engine.use_cases.evaluation import (
    DataGap,
    Evaluator,
    MealAssumptions,
)
from smart_buffet.modules.optimizer.engine.use_cases.portions import portion_of
from smart_buffet.modules.optimizer.engine.use_cases.questions import QuestionTopic, questions_for
from smart_buffet.modules.optimizer.engine.use_cases.solver import Item, Knapsack, heaviest_fill
from smart_buffet.modules.optimizer.service import TicketAdvisor, TicketRequest
from smart_buffet.shared.models import (
    AllergenGroup,
    AllergenStatus,
    Dish,
    DishGroup,
    PriceReference,
    Provenance,
    TicketTier,
)
from tests.support import diner

STEP, CAP = DEFAULT_POLICY.step_g, DEFAULT_POLICY.group_cap_g
MILK, NUTS = AllergenGroup.MILK, AllergenGroup.NUTS
NOISE = 1e-6


def better(new, old):
    if old is None or new[0] > old[0] + NOISE:
        return True
    return new[0] >= old[0] - NOISE and new[1] > old[1] + NOISE


def reference_plan(items, capacity, decay=1.0, floor=0, required=None):
    """(score, value, weight) of the best plan, or None. One full run for one question."""
    # State: (weight so far, weight of the current group). Items must come group by group.
    states = {(0, 0): (0.0, 0.0)}
    for group in sorted({item.group for item in items} | {DishGroup.VEGETABLE}):
        for item in (item for item in items if item.group == group):
            updated = {}
            for (total, used), (score, value) in states.items():
                for count in range(item.id == required, item.max_portions + 1):
                    grams = count * item.weight
                    if used + grams > CAP or total + grams > capacity:
                        break
                    gain = sum(item.value * item.preference * decay**k for k in range(count))
                    new = (score + gain, value + count * item.value)
                    key = (total + grams, used + grams)
                    if better(new, updated.get(key)):
                        updated[key] = new
            states = updated
        closed = {}
        for (total, used), new in states.items():
            if group == DishGroup.VEGETABLE and used < floor:
                continue
            if better(new, closed.get((total, 0))):
                closed[total, 0] = new
        states = closed
    best = None
    for (total, _), new in sorted(states.items()):
        if better(new, best):
            best = (*new, total)
    return best


def random_menu(rng, count, kind):
    groups = list(DishGroup)
    if kind == "no vegetables":
        groups.remove(DishGroup.VEGETABLE)
    groups = rng.sample(groups, rng.randint(2, len(groups)))
    ties = kind == "ties"
    answers = [
        AllergenStatus.NOT_REPORTED,
        AllergenStatus.NOT_REPORTED,
        AllergenStatus.UNVERIFIED,
        AllergenStatus.UNANSWERED,
    ]
    return tuple(
        Dish(
            f"d{n}",
            f"dish {n}",
            rng.choice(groups),
            PriceReference(
                rng.choice([200_000, 400_000]) if ties else rng.randrange(20_000, 900_000),
                Provenance.USER,
            )
            if rng.random() > 0.05
            else None,
            rng.choice([50, 100]) if ties else rng.randint(20, 280),
            rng.choice([0.5, 1.0]),
            allergens={MILK: rng.choice(answers)},
            precooked_price=PriceReference(300_000, Provenance.USER)
            if rng.random() < 0.2
            else None,
            max_portions=rng.choice([None, None, 1, 2]),
        )
        for n in range(count)
    )


def random_cases(seed, count, dishes=9):
    rng = random.Random(seed)
    for case in range(count):
        kind = ("plain", "ties", "no vegetables")[case % 3]
        menu = random_menu(rng, rng.randint(1, dishes), kind)
        stars = {dish.id: rng.randint(1, 5) for dish in menu if rng.random() < 0.5}
        avoided = frozenset(dish.id for dish in menu if rng.random() < 0.05)
        person = diner(
            rng.choice([150, 300, 450, 800]), MILK, stars=stars, avoided_dish_ids=avoided
        )
        assumptions = MealAssumptions(rng.random() < 0.3, rng.choice([None, 1, 2]))
        yield case, menu, person, assumptions, rng.randrange(30_000, 500_000, 1000)


class AgainstFullSolves(unittest.TestCase):
    def items(self, dishes, person, style, assumptions, scenario):
        strength = DEFAULT_POLICY.styles[style].preference_strength
        limit = assumptions.max_portions or DEFAULT_POLICY.default_max_portions
        items = []
        for dish in dishes:
            portion = portion_of(dish, scenario, DEFAULT_POLICY, precooked=assumptions.precooked)
            items.append(
                Item(
                    dish.id,
                    dish.group,
                    portion.value,
                    portion.edible_g,
                    min(limit, dish.max_portions or limit),
                    (person.stars_for(dish.id) / 3) ** strength,
                )
            )
        return items

    def solve(self, items, person, style, **options):
        """(plan, whether the vegetable minimum was given up)."""
        rule = DEFAULT_POLICY.styles[style]
        run = (items, person.capacity_g, rule.decay)
        plan = reference_plan(*run, floor=rule.min_vegetable_g, **options)
        return (plan, False) if plan else (reference_plan(*run, **options), True)

    def value(self, dishes, person, style, assumptions):
        low, base, high = (
            self.solve(self.items(dishes, person, style, assumptions, s), person, style)[0][1]
            for s in Scenario
        )
        return [min(low, base), base, max(high, base)]

    def assertClose(self, actual, expected):
        for one, other in zip(actual, expected, strict=True):
            self.assertAlmostEqual(one, other, delta=NOISE * max(1, abs(other)))

    def test_every_hypothetical_value(self):
        added = required = impossible = 0
        for case, menu, person, assumptions, price in random_cases(3, 60):
            for style in EatingStyle:
                with self.subTest(case=case, style=style):
                    evaluation, tables = Evaluator().evaluate_with_tables(
                        menu, price, person, style, assumptions
                    )
                    usable = evaluation.menu.dishes(Eligibility.ELIGIBLE)
                    waiting = evaluation.menu.dishes(Eligibility.UNVERIFIED, Eligibility.UNANSWERED)
                    given = (person, style, assumptions)
                    self.assertClose(evaluation.value, self.value(usable, *given))
                    self.assertClose(
                        tables.value_with_all(waiting), self.value((*usable, *waiting), *given)
                    )
                    for dish, value in zip(waiting, tables.values_with_each(waiting), strict=True):
                        self.assertClose(value, self.value((*usable, dish), *given))
                        added += 1

                    changes = Evaluator().value_changes_if_included(evaluation, usable, tables)
                    items = self.items(usable, person, style, assumptions, Scenario.BASE)
                    for dish, change in zip(usable, changes, strict=True):
                        plan, missed = self.solve(items, person, style, required=dish.id)
                        if plan is None or (missed and not evaluation.vegetable_floor_missed):
                            self.assertIsNone(change)
                            impossible += 1
                        else:
                            self.assertClose([change], [plan[1] - evaluation.value.base])
                            required += 1
        self.assertGreater(min(added, required, impossible), 20, "each branch must be exercised")

    def test_every_smaller_capacity(self):
        """One set of tables also answers for less room, with or without a minimum."""
        rng = random.Random(8)
        groups = list(DishGroup)[2:6]  # vegetables included
        for case in range(60):
            items = [
                Item(
                    str(n),
                    rng.choice(groups),
                    rng.randint(1, 200),
                    STEP * rng.randint(4, 40),
                    rng.randint(1, 3),
                    rng.choice([1 / 3, 1, 5 / 3]),
                )
                for n in range(7)
            ]
            *listed, extra = items
            knapsack = Knapsack(
                listed,
                600,
                step=STEP,
                group_cap=CAP,
                decay=0.8,
                floor_group=DishGroup.VEGETABLE,
            )
            for capacity in (0, 60, 200, 600):
                for floor in (0, 80):
                    with self.subTest(case=case, capacity=capacity, floor=floor):
                        plan = knapsack.plans(floor, capacity)[-1]
                        expected = reference_plan(listed, capacity, 0.8, floor)
                        self.assertEqual(plan is None, expected is None)
                        if plan is not None:
                            self.assertClose((plan.score, plan.value, plan.weight), expected)
                        expected = reference_plan(items, capacity, 0.8, floor)
                        for value in (
                            knapsack.value_adding_all([extra], floor, capacity),
                            *knapsack.values_adding_each([extra], floor, capacity),
                        ):
                            self.assertEqual(value is None, expected is None)
                            if value is not None:
                                self.assertClose([value], [expected[1]])

    def test_heaviest_fill(self):
        rng = random.Random(5)
        for case in range(200):
            items = []
            for n in range(rng.randint(0, 6)):
                grams = STEP * rng.randint(1, 60)
                items.append(Item(str(n), rng.choice("AB"), grams, grams, rng.randint(1, 3)))
            capacity = rng.choice([150, 300, 800])
            with self.subTest(case=case):
                self.assertEqual(
                    heaviest_fill(items, capacity, step=STEP, group_cap=CAP),
                    reference_plan(items, capacity)[2],
                )


class SharedTables(unittest.TestCase):
    def test_advice_equals_separate_calls(self):
        """Sharing tables inside `advise` changes nothing, not even the order of questions."""
        for case, menu, person, assumptions, price in random_cases(4, 60, dishes=14):
            tier = TicketTier("t", "T", price, tuple(dish.id for dish in menu))
            advisor = TicketAdvisor(InMemoryRestaurants((Restaurant("r", "R", menu, (tier,)),)))
            for style in EatingStyle:
                with self.subTest(case=case, style=style):
                    request = TicketRequest("r", "t", person, style, assumptions)
                    advice = advisor.advise(request)
                    alone = Evaluator().evaluate(menu, price, person, style, assumptions)
                    self.assertEqual(
                        (advice.evaluation, *advice.other_styles),
                        advisor.evaluate_styles(request),
                    )
                    self.assertEqual(advice.evaluation, alone)
                    self.assertEqual(advice.questions, questions_for(alone, Evaluator()))
                    for entry in advice.not_chosen:
                        change = Evaluator().value_change_if_included(alone, entry.dish)
                        self.assertEqual(entry.value_change is None, change is None)
                        if change is not None:
                            self.assertAlmostEqual(entry.value_change, change, places=3)

    def test_dishes_that_matter_equally_are_asked_about_in_menu_order(self):
        # The same amounts added up in another order differ in the last digit. On this menu, that
        # digit alone would decide which of several equally decisive dishes comes first.
        def dish(name, group, *, answered=False, big=False):
            price = PriceReference(869_000 if big else 775_000, Provenance.USER)
            allergens = {MILK: AllergenStatus.NOT_REPORTED} if answered else {}
            return Dish(name, name, group, price, 133.3 if big else 120, allergens=allergens)

        dishes = (
            dish("a", DishGroup.DESSERT, big=True),
            dish("b", DishGroup.STARCH, big=True),
            dish("c", DishGroup.MEAT),
            dish("d", DishGroup.DIMSUM),
            dish("e", DishGroup.FISH, answered=True, big=True),
            dish("f", DishGroup.MOLLUSC, big=True),
            dish("g", DishGroup.MEAT, answered=True),
            dish("h", DishGroup.DIMSUM, answered=True),
        )
        person = diner(300, MILK, stars={"c": 5, "d": 5})
        result = Evaluator().evaluate(dishes, 57_000, person, EatingStyle.PERSONALIZED)
        values = [
            Evaluator().tables_for(result).values_with_each([dish])[0].base
            for dish in result.menu.dishes(Eligibility.UNVERIFIED)
        ]
        moves = [round(abs(value - result.value.base), 3) for value in values]
        expected = sorted(zip("abcdf", moves, strict=True), key=lambda pair: -pair[1])
        self.assertLess(len(set(moves)), len(moves), "the menu must contain ties")
        asked = [
            dish.id
            for question in questions_for(result, Evaluator())
            for dish in question.dishes
            if question.topic in (QuestionTopic.ALLERGENS, QuestionTopic.REMAINING_ALLERGENS)
        ]
        self.assertEqual(asked, [name for name, _ in expected])

    def test_unverified_dishes_stay_out_of_every_shown_number(self):
        """D-16, with the tables that also hold hypothetical values."""
        for case, menu, person, assumptions, price in random_cases(6, 40):
            for style in EatingStyle:
                with self.subTest(case=case, style=style):
                    evaluation, tables = Evaluator().evaluate_with_tables(
                        menu, price, person, style, assumptions
                    )
                    usable = evaluation.menu.dishes(Eligibility.ELIGIBLE)
                    only_usable = Evaluator().evaluate(usable, price, person, style, assumptions)
                    self.assertEqual(evaluation.value, only_usable.value)
                    self.assertEqual(evaluation.curve, only_usable.curve)
                    self.assertEqual(evaluation.items, only_usable.items)
                    # Asking the hypothetical questions first must not change the real answers.
                    waiting = evaluation.menu.dishes(Eligibility.UNVERIFIED, Eligibility.UNANSWERED)
                    tables.value_with_all(waiting)
                    tables.values_with_each(waiting)
                    self.assertEqual(tables.curve()[0], evaluation.curve)

    def moves(self, result, dishes):
        """Would the verdict move if all of these dishes could be eaten too?"""
        usable = result.menu.dishes(Eligibility.ELIGIBLE)
        value = Evaluator().value_range(
            (*usable, *dishes), result.profile, result.style, result.assumptions
        )
        return value.passed(result.price) != result.passed

    def test_each_dish_alone_and_all_together_decide_the_gap(self):
        """D-51, recomputed with one separate evaluation per hypothesis."""
        blocked = 0
        for case, menu, person, assumptions, price in random_cases(7, 40):
            for style in EatingStyle:
                with self.subTest(case=case, style=style):
                    result = Evaluator().evaluate(menu, price, person, style, assumptions)
                    unverified = result.menu.dishes(Eligibility.UNVERIFIED)
                    unanswered = result.menu.dishes(Eligibility.UNANSWERED)
                    first, second = (
                        any(self.moves(result, some) for some in (dishes, *((d,) for d in dishes)))
                        for dishes in (unverified, unanswered)
                    )
                    if not first and not second and unverified and unanswered:
                        first = second = self.moves(result, (*unverified, *unanswered))
                    # D-59: or answers of "it contains that" would leave too few valued dishes.
                    usable = len(result.menu.dishes(Eligibility.ELIGIBLE))
                    missing = len(result.menu.dishes(Eligibility.MISSING_DATA))
                    now, all_refused, unanswered_refused = (
                        10 * valued >= 7 * (valued + missing)
                        for valued in (
                            usable + len(unanswered) + len(unverified),
                            usable,
                            usable + len(unverified),
                        )
                    )
                    if result.passed < 3 and now and not all_refused:
                        first = first or bool(unverified)
                        second = second or not unanswered_refused
                    self.assertEqual(DataGap.ALLERGENS_UNVERIFIED in result.gaps, first)
                    self.assertEqual(DataGap.ALLERGENS_UNANSWERED in result.gaps, second)
                    blocked += first or second
        self.assertGreater(blocked, 20)


if __name__ == "__main__":
    unittest.main()
