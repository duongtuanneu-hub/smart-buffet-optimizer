import unittest
from dataclasses import replace
from unittest.mock import Mock

from smart_buffet.modules.menu.memory import InMemoryRestaurants
from smart_buffet.modules.menu.models import Restaurant, merge_duplicates
from smart_buffet.modules.menu.service import DishChanges, MenuEditor
from smart_buffet.modules.optimizer.engine.domain.policy import EatingStyle
from smart_buffet.modules.optimizer.engine.use_cases.evaluation import MealAssumptions, Verdict
from smart_buffet.modules.optimizer.engine.use_cases.questions import (
    GENERAL_TOPICS,
    Priority,
    QuestionTopic,
)
from smart_buffet.modules.optimizer.service import Changes, TicketAdvisor, TicketRequest
from smart_buffet.modules.profile_qa.service import record_allergen_answer
from smart_buffet.shared.errors import ConflictError, NotFoundError, ValidationError
from smart_buffet.shared.models import (
    AllergenGroup,
    AllergenStatus,
    Dish,
    DishGroup,
    PriceReference,
    Provenance,
    TicketTier,
)
from tests.support import CATALOG, diner

CRUSTACEANS = AllergenGroup.CRUSTACEANS


class Advising(unittest.TestCase):
    def setUp(self):
        self.advisor = TicketAdvisor(InMemoryRestaurants(CATALOG.restaurants))
        self.request = TicketRequest("mau", "premium", diner(), EatingStyle.MAX_VALUE)

    def test_balanced_is_the_default_with_max_value_as_reference(self):  # D-49
        advice = self.advisor.advise(replace(self.request, style=None))
        self.assertIs(advice.evaluation.style, EatingStyle.BALANCED)
        self.assertIs(advice.other_styles[0].style, EatingStyle.MAX_VALUE)
        self.assertEqual(advice.other_styles[0], self.advisor.evaluate(self.request))

    def test_stars_change_only_personalized(self):  # D-50
        chosen = replace(self.request, style=EatingStyle.PERSONALIZED)
        result = self.advisor.what_if(chosen, Changes(stars={"muc": 5, "cua": 1}))
        before, after = (
            {i.dish.id: i.portions for i in e.items} for e in (result.before, result.after)
        )
        self.assertGreater(after["muc"], before.get("muc", 0))
        self.assertLess(after.get("cua", 0), before["cua"])
        self.assertNotEqual(result.before.value, result.after.value)
        self.assertTrue(result.after.break_even.base and result.after.is_conclusive)
        for style in (EatingStyle.MAX_VALUE, EatingStyle.BALANCED):
            result = self.advisor.what_if(
                replace(self.request, style=style), Changes(stars={"muc": 5})
            )
            self.assertEqual(result.before.value, result.after.value)

    def test_what_if_keeps_the_other_stars(self):
        request = replace(self.request, profile=diner(stars={"cua": 1}))
        after = self.advisor.what_if(request, Changes(stars={"muc": 5})).after
        self.assertEqual(dict(after.profile.stars), {"cua": 1, "muc": 5})

    def test_a_promised_verdict_is_the_one_you_get(self):
        checked = 0
        for restaurant in CATALOG.restaurants:
            for tier in ("standard", "premium"):
                for style in EatingStyle:
                    for person in (diner(), diner(450, CRUSTACEANS), diner(300, CRUSTACEANS)):
                        request = TicketRequest(restaurant.id, tier, person, style)
                        for question in self.advisor.advise(request).questions:
                            if question.verdict_if_so is None:
                                continue
                            change = {
                                QuestionTopic.PRECOOKED: Changes(precooked=True),
                                QuestionTopic.PORTION_LIMIT: Changes(max_portions=1),
                            }[question.topic]
                            after = self.advisor.what_if(request, change).after
                            self.assertIs(after.verdict, question.verdict_if_so)
                            checked += 1
        self.assertGreater(checked, 3)

    def test_answered_general_questions_are_not_repeated(self):
        request = replace(self.request, answered=frozenset(GENERAL_TOPICS))
        self.assertEqual(self.advisor.advise(request).questions, ())

    def test_advice_covers_every_style_and_explains_choices(self):
        advice = self.advisor.advise(self.request)
        self.assertIs(advice.evaluation.style, EatingStyle.MAX_VALUE)
        styles = {e.style for e in (advice.evaluation, *advice.other_styles)}
        self.assertEqual(styles, set(EatingStyle))
        change = {entry.dish.id: entry.value_change for entry in advice.not_chosen}
        # The sample explanation in docs/sprint/06_API_CANDIDATES_DRAFT.md.
        self.assertEqual(round(change["tom-su"]), -24352)
        self.assertEqual(round(change["hau"]), -26426)
        self.assertNotIn("ghe", change)

    def test_questions_say_what_would_flip_the_verdict(self):
        questions = {q.topic: q for q in self.advisor.advise(self.request).questions}
        precooked = questions[QuestionTopic.PRECOOKED]
        self.assertIs(precooked.priority, Priority.HIGH)
        self.assertIs(precooked.verdict_if_so, Verdict.LEANING_NOT_WORTH_IT)
        self.assertEqual({d.id for d in precooked.dishes}, {"ghe", "cua"})
        self.assertNotIn(QuestionTopic.ALLERGENS, questions)

    def test_what_if_changes_nothing_for_real(self):
        changes = Changes(capacity_g=300, payable_price=500000, style=EatingStyle.BALANCED)
        result = self.advisor.what_if(self.request, changes)
        self.assertEqual((result.before.profile.capacity_g, result.before.price), (450, 675000))
        self.assertEqual((result.after.profile.capacity_g, result.after.price), (300, 500000))
        self.assertIs(result.after.style, EatingStyle.BALANCED)
        self.assertEqual(self.advisor.evaluate(self.request), result.before)

    def test_what_if_can_turn_precooked_off_and_keeps_allergens(self):
        request = replace(
            self.request,
            profile=diner(450, CRUSTACEANS),
            assumptions=MealAssumptions(precooked=True),
        )
        after = self.advisor.what_if(request, Changes(precooked=False, capacity_g=500)).after
        self.assertFalse(after.assumptions.precooked)
        self.assertEqual(after.profile.allergens, {CRUSTACEANS})

    def test_compare_accepts_a_dish_only_one_tier_has(self):
        person = diner(avoided_dish_ids={"ghe"}, stars={"cua": 5})
        comparison = self.advisor.compare(replace(self.request, profile=person), "standard")
        self.assertNotIn("ghe", [i.dish.id for i in comparison.first.items])

    def test_reference_computations_share_one_snapshot_but_later_requests_read_again(self):
        restaurant = CATALOG.restaurants[0]
        reader = Mock(spec=["get"])
        reader.get.side_effect = [restaurant, replace(restaurant, name="Updated menu")]
        advisor = TicketAdvisor(reader)
        request = replace(self.request, style=EatingStyle.PERSONALIZED)
        comparison, reference = advisor.compare_with_reference(request, "standard")
        self.assertEqual(comparison.first.style, EatingStyle.PERSONALIZED)
        self.assertEqual(reference.first.style, EatingStyle.MAX_VALUE)
        reader.get.assert_called_once_with(request.restaurant_id)
        next_ticket = advisor.for_ticket(request)
        self.assertEqual(next_ticket.restaurant.name, "Updated menu")
        _, baseline = next_ticket.what_if_with_reference(Changes(capacity_g=300))
        self.assertEqual(baseline.after.style, EatingStyle.MAX_VALUE)
        self.assertEqual(reader.get.call_count, 2)

    def test_rejected_requests(self):
        for profile in (diner(149), diner(801), diner(avoided_dish_ids={"nope"})):
            with self.assertRaises(ValidationError):
                self.advisor.evaluate(replace(self.request, profile=profile))
        for changes in (Changes(capacity_g=5000), Changes(payable_price=0)):
            with self.assertRaises(ValidationError):
                self.advisor.what_if(self.request, changes)
        with self.assertRaises(ValidationError):
            self.advisor.compare(self.request, "premium")
        for change in ({"restaurant_id": "x"}, {"tier_id": "x"}):
            with self.assertRaises(NotFoundError):
                self.advisor.evaluate(replace(self.request, **change))


class Editing(unittest.TestCase):
    def setUp(self):
        self.restaurants = InMemoryRestaurants(CATALOG.restaurants)
        self.editor = MenuEditor(self.restaurants)

    def stored(self, dish_id, restaurant_id="mau"):
        return self.restaurants.get(restaurant_id).dish(dish_id)

    def test_new_name_or_group_drops_answers(self):
        for dish_id, changes in (
            ("suon-heo", DishChanges(name="Sườn sốt")),
            ("rau-cu", DishChanges(group=DishGroup.DIMSUM)),
        ):
            before = self.stored(dish_id).allergen_status(CRUSTACEANS)
            self.assertIs(before, AllergenStatus.NOT_REPORTED)
            self.editor.update_dish("mau", dish_id, changes)
            after = self.stored(dish_id).allergen_status(CRUSTACEANS)
            self.assertIs(after, AllergenStatus.UNVERIFIED)

    def test_known_allergen_survives_a_rename(self):
        self.editor.update_dish("mau", "ghe", DishChanges(name="Món đặc biệt"))
        self.assertIs(self.stored("ghe").allergen_status(CRUSTACEANS), AllergenStatus.CONTAINS)

    def test_price_and_weight_keep_answers_and_become_user_data(self):
        self.editor.update_dish("mau", "ghe", DishChanges(price_per_kg=500000, portion_g=90))
        dish = self.stored("ghe")
        self.assertIs(dish.price.provenance, Provenance.USER)
        self.assertIs(dish.portion_provenance, Provenance.USER)
        status = dish.allergen_status(AllergenGroup.MOLLUSCS)
        self.assertIs(status, AllergenStatus.NOT_REPORTED)

    def test_each_price_changes_alone_and_keeps_its_evidence(self):
        before = self.stored("ghe")
        self.editor.update_dish("mau", "ghe", DishChanges(price_per_kg=500_000))
        after = self.stored("ghe")
        self.assertEqual(after.precooked_price, before.precooked_price)
        self.assertIsNone(after.price.source_label, "the shop never said this number")

        self.editor.update_dish("mau", "cua", DishChanges(precooked_price_per_kg=300_000))
        crab = self.stored("cua")
        self.assertEqual(crab.price, CATALOG.restaurants[0].dish("cua").price)
        self.assertEqual(crab.precooked_price.price_per_kg, 300_000)
        self.assertIs(crab.precooked_price.provenance, Provenance.USER)

    def test_sending_the_same_prices_keeps_their_source(self):
        before = self.stored("ghe")
        same = DishChanges(
            price_per_kg=before.price.price_per_kg,
            precooked_price_per_kg=before.precooked_price.price_per_kg,
        )
        self.assertEqual(self.editor.update_dish("mau", "ghe", same), before)

    def test_erasing_is_explicit_and_touches_nothing_else(self):
        before = self.stored("ghe")
        self.editor.update_dish("mau", "ghe", DishChanges(erase=frozenset({"price_per_kg"})))
        self.assertEqual(self.stored("ghe"), replace(before, price=None))
        everything = frozenset(
            {"price_per_kg", "precooked_price_per_kg", "portion_g", "max_portions"}
        )
        self.editor.update_dish("mau", "ghe", DishChanges(erase=everything))
        dish = self.stored("ghe")
        self.assertFalse(dish.is_valued)
        self.assertIsNone(dish.precooked_price)
        self.assertEqual((dish.name, dish.allergens), (before.name, before.allergens))
        with self.assertRaises(ValidationError):
            DishChanges(erase=frozenset({"name"}))
        with self.assertRaises(ValidationError):
            DishChanges(portion_g=5, erase=frozenset({"portion_g"}))

    def test_renaming_does_not_confirm_a_suggested_classification(self):
        self.editor.update_dish("mau", "chao-tom", DishChanges(name="Chạo tôm"))
        self.assertFalse(self.stored("chao-tom").classification_confirmed)
        self.editor.update_dish("mau", "chao-tom", DishChanges(group=DishGroup.CRUSTACEAN))
        self.assertTrue(self.stored("chao-tom").classification_confirmed)

    def test_answers_are_per_allergen_per_dish_and_per_restaurant(self):
        record_allergen_answer(
            self.restaurants, "chua-hoi", "oc-huong", CRUSTACEANS, AllergenStatus.NOT_REPORTED
        )
        dish, other = self.stored("oc-huong", "chua-hoi"), self.stored("ca-hoi", "chua-hoi")
        self.assertIs(dish.allergen_status(CRUSTACEANS), AllergenStatus.NOT_REPORTED)
        self.assertIs(dish.allergen_status(AllergenGroup.FISH), AllergenStatus.UNVERIFIED)
        self.assertIs(other.allergen_status(CRUSTACEANS), AllergenStatus.UNVERIFIED)

    def test_a_known_allergen_cannot_be_answered_away(self):
        for answer in (AllergenStatus.NOT_REPORTED, AllergenStatus.UNANSWERED):
            with self.assertRaises(ConflictError):
                record_allergen_answer(self.restaurants, "mau", "ghe", CRUSTACEANS, answer)
        with self.assertRaises(ValidationError):
            record_allergen_answer(
                self.restaurants, "mau", "ghe", CRUSTACEANS, AllergenStatus.UNVERIFIED
            )

    def test_a_late_answer_does_not_stick_to_a_changed_dish(self):
        def answer(**asked):
            return record_allergen_answer(
                self.restaurants,
                "mau",
                "suon-heo",
                CRUSTACEANS,
                AllergenStatus.NOT_REPORTED,
                **asked,
            )

        old = self.stored("suon-heo")
        asked = {"asked_name": old.name.upper(), "asked_group": old.group}
        answer(**asked)
        for changes in (DishChanges(name="Sườn sốt tôm"), DishChanges(old.name, DishGroup.DIMSUM)):
            self.editor.update_dish("mau", "suon-heo", changes)
            with self.assertRaises(ConflictError):
                answer(**asked)
            status = self.stored("suon-heo").allergen_status(CRUSTACEANS)
            self.assertIs(status, AllergenStatus.UNVERIFIED)

    def test_moving_a_dish_out_of_shellfish_keeps_the_allergen(self):
        dish = Dish("x", "Há cảo tôm", DishGroup.CRUSTACEAN)
        self.restaurants.add(Restaurant("r", "R", (dish,), ()))
        self.editor.update_dish("r", "x", DishChanges(group=DishGroup.DIMSUM))
        self.assertIs(self.stored("x", "r").allergen_status(CRUSTACEANS), AllergenStatus.CONTAINS)

    def test_correcting_an_unconfirmed_group_keeps_its_warning_too(self):  # D-58
        dish = Dish("x", "Rau câu", DishGroup.FISH, classification_confirmed=False)
        self.restaurants.add(Restaurant("r", "R", (dish,), ()))
        self.editor.update_dish("r", "x", DishChanges(group=DishGroup.DESSERT))
        status = self.stored("x", "r").allergen_status(AllergenGroup.FISH)
        self.assertIs(status, AllergenStatus.CONTAINS)

    def test_a_dish_turned_into_shellfish_cannot_be_answered_away(self):
        changes = DishChanges(name="Ghẹ rang me", group=DishGroup.CRUSTACEAN)
        self.editor.update_dish("mau", "suon-heo", changes)
        with self.assertRaises(ConflictError):
            record_allergen_answer(
                self.restaurants, "mau", "suon-heo", CRUSTACEANS, AllergenStatus.NOT_REPORTED
            )

    def test_remove(self):
        self.editor.remove_dish("mau", "ghe")
        restaurant = self.restaurants.get("mau")
        self.assertNotIn("ghe", restaurant.tier("premium").dish_ids)
        with self.assertRaises(NotFoundError):
            restaurant.dish("ghe")
        self.assertTrue(self.stored("ghe", "chua-hoi"))

    def test_failed_edit_saves_nothing(self):
        before = self.restaurants.get("mau")
        for changes in (
            DishChanges(name=" "),
            DishChanges(price_per_kg=0),
            DishChanges(price_per_kg=10**400),
            DishChanges(portion_g=10**400),
            DishChanges(portion_g=-1),
        ):
            with self.assertRaises(ValidationError):
                self.editor.update_dish("mau", "ghe", changes)
        with self.assertRaises(ConflictError):
            self.editor.update_dish("mau", "ghe", DishChanges(name="CUA  hấp bia"))
        self.assertIs(self.restaurants.get("mau"), before)


class Models(unittest.TestCase):
    def test_duplicate_names_tv19(self):
        dishes = [
            Dish("1", "Ghẹ hấp", DishGroup.CRUSTACEAN),
            Dish("2", "ghẹ  hấp ", DishGroup.CRUSTACEAN),
            Dish("3", "Ghe hấp", DishGroup.CRUSTACEAN),
        ]
        unique, repeated = merge_duplicates(dishes)
        self.assertEqual([d.id for d in unique], ["1", "3"], "accents make a different name")
        self.assertEqual([d.id for d in repeated], ["2"])
        with self.assertRaises(ValidationError):
            Restaurant("r", "R", tuple(dishes), ())

    def test_names_lose_control_and_invisible_characters(self):
        dish = Dish("a", "T\x1b[2Jô\u200bm\u202e \ud800sú", DishGroup.CRUSTACEAN)
        self.assertEqual(dish.name, "T[2Jôm sú")

    def test_invalid_values(self):
        for number, build in enumerate(
            (
                lambda: Dish("", "A", DishGroup.FISH),
                lambda: Dish("a", "A", DishGroup.FISH, portion_g=0),
                lambda: Dish("a", "A", DishGroup.FISH, portion_g=float("nan")),
                lambda: Dish("a", "A", DishGroup.FISH, edible_ratio=1.2),
                lambda: Dish("a", "A", DishGroup.FISH, max_portions=0),
                lambda: TicketTier("t", "T", True, ()),
                lambda: TicketTier("t", "T", 1, (), tax_percent=-1),
                lambda: TicketTier("t", "T", 1, ("a", "a")),
                lambda: Restaurant("r", "R", (), (TicketTier("t", "T", 1, ("ghost",)),)),
                lambda: Dish("a\x1b", "A", DishGroup.FISH),
                lambda: Dish("a", "\u200b", DishGroup.FISH),
                lambda: TicketTier("t", "T", 10**400, ()),
                lambda: PriceReference(1, Provenance.USER, source_label={"a": 1}),
                lambda: PriceReference(1, Provenance.USER, source_url="javascript:x"),
                lambda: diner(avoided_dish_ids="ghe"),
                lambda: diner(0),
                lambda: diner(450, stars={"a": 6}),
                lambda: MealAssumptions(max_portions=0),
            )
        ):
            with self.subTest(number), self.assertRaises(ValidationError):
                build()
