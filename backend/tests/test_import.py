"""Saving dishes a restaurant may already have (D-57)."""

import time
import unittest

from smart_buffet.modules.menu.csv_menu import parse_csv_menu
from smart_buffet.modules.menu.memory import InMemoryRestaurants
from smart_buffet.modules.menu.service import (
    MAX_DISHES,
    DishEntry,
    DuplicateAction,
    DuplicateDishesError,
    ImportOutcome,
    MenuEditor,
)
from smart_buffet.modules.profile_qa.service import record_allergen_answer
from smart_buffet.shared.errors import ConflictError, ValidationError
from smart_buffet.shared.models import AllergenGroup, AllergenStatus, DishGroup, Provenance
from tests.support import CATALOG

CRUSTACEANS = AllergenGroup.CRUSTACEANS
SKIP, UPDATE, CREATE = DuplicateAction.SKIP, DuplicateAction.UPDATE, DuplicateAction.CREATE


class Importing(unittest.TestCase):
    def setUp(self):
        self.restaurants = InMemoryRestaurants(CATALOG.restaurants)
        self.editor = MenuEditor(self.restaurants)
        self.rib = self.stored("suon-heo")

    def stored(self, dish_id):
        return self.restaurants.get("mau").dish(dish_id)

    def save(self, *entries):
        return self.editor.import_dishes("mau", entries)

    def test_new_dishes_join_their_tiers_unverified(self):
        entry = DishEntry("Bò cuộn", DishGroup.MEAT, 300000, 80, tier_ids=["premium"])
        result = self.save(entry)[0]
        self.assertIs(result.outcome, ImportOutcome.CREATED)
        dish = self.stored(result.dish_id)
        self.assertIs(dish.price.provenance, Provenance.USER)
        for group in AllergenGroup:
            self.assertIs(dish.allergen_status(group), AllergenStatus.UNVERIFIED)
        self.assertIn(dish.id, self.restaurants.get("mau").tier("premium").dish_ids)
        self.assertNotIn(dish.id, self.restaurants.get("mau").tier("standard").dish_ids)

    def test_one_undecided_duplicate_stops_the_whole_import(self):
        before = self.restaurants.get("mau")
        with self.assertRaises(DuplicateDishesError) as caught:
            self.save(
                DishEntry("Món mới", DishGroup.MEAT),
                DishEntry(self.rib.name.upper(), DishGroup.DIMSUM, price_per_kg=1),
                DishEntry("món  MỚI", DishGroup.MEAT),
            )
        self.assertIs(self.restaurants.get("mau"), before)
        known, repeated = caught.exception.conflicts
        self.assertEqual((known.index, known.existing_id), (1, "suon-heo"))
        self.assertEqual(set(known.would_change), {"group", "price_per_kg", "allergens"})
        self.assertIn(CRUSTACEANS, known.answers_to_ask_again)
        self.assertEqual((repeated.index, repeated.existing_id), (2, None))

    def test_skip_keeps_the_old_dish(self):
        result = self.save(DishEntry(self.rib.name, DishGroup.FISH, 1, on_duplicate=SKIP))[0]
        self.assertIs(result.outcome, ImportOutcome.SKIPPED)
        self.assertEqual(self.stored("suon-heo"), self.rib)

    def test_update_keeps_what_the_import_does_not_know(self):
        result = self.save(
            DishEntry(self.rib.name, self.rib.group, portion_g=77, on_duplicate=UPDATE)
        )[0]
        dish = self.stored("suon-heo")
        self.assertEqual((result.outcome, result.changed), (ImportOutcome.UPDATED, ("portion_g",)))
        self.assertEqual((dish.price, dish.edible_ratio), (self.rib.price, self.rib.edible_ratio))
        self.assertEqual(dish.allergens, self.rib.allergens)
        self.assertIn("suon-heo", self.restaurants.get("mau").tier("premium").dish_ids)

    def test_the_same_price_keeps_its_source(self):
        crab = self.stored("ghe")
        price = crab.price.price_per_kg
        result = self.save(DishEntry(crab.name, crab.group, price, on_duplicate=UPDATE))[0]
        self.assertEqual(result.changed, ())
        self.assertEqual(self.stored("ghe"), crab)

    def test_confirming_a_group_is_reported_as_a_change(self):
        guess = self.stored("chao-tom")
        self.assertFalse(guess.classification_confirmed)
        with self.assertRaises(DuplicateDishesError) as caught:
            self.save(DishEntry(guess.name, guess.group))
        change = caught.exception.conflicts[0].would_change
        self.assertEqual(change, ("classification_confirmed",))

    def test_an_endless_name_is_refused_quickly(self):
        name = "a" + "\u0315\u0300" * 100_000  # takes minutes to normalise
        started = time.perf_counter()
        menu = parse_csv_menu(
            f"ten_mon,nhom,gia_kg,gram_phan\n{name[:100_000]},thit,1,1\n".encode()
        )
        with self.assertRaises(ValidationError):
            self.save(DishEntry(name, DishGroup.MEAT))
        self.assertLess(time.perf_counter() - started, 1)
        self.assertEqual((menu.dishes, len(menu.errors)), ((), 1))

    def test_an_update_of_the_group_asks_about_allergens_again(self):
        self.save(DishEntry(self.rib.name, DishGroup.DIMSUM, on_duplicate=UPDATE))
        status = self.stored("suon-heo").allergen_status(CRUSTACEANS)
        self.assertIs(status, AllergenStatus.UNVERIFIED)

    def test_an_import_cannot_clear_a_known_allergen(self):
        crab = self.stored("ghe")
        self.save(DishEntry(crab.name, DishGroup.DIMSUM, on_duplicate=UPDATE))
        self.assertIs(self.stored("ghe").allergen_status(CRUSTACEANS), AllergenStatus.CONTAINS)
        with self.assertRaises(ConflictError):
            record_allergen_answer(
                self.restaurants, "mau", "ghe", CRUSTACEANS, AllergenStatus.NOT_REPORTED
            )

    def test_create_needs_a_free_name(self):
        def entry(new_name):
            return DishEntry(self.rib.name, DishGroup.MEAT, on_duplicate=CREATE, new_name=new_name)

        with self.assertRaises(ValidationError) as caught:
            self.save(entry(None))
        self.assertEqual(caught.exception.field, "dishes[0].new_name")
        with self.assertRaises(DuplicateDishesError):
            self.save(entry(self.stored("ghe").name))
        result = self.save(entry("Sườn phần lớn"))[0]
        self.assertIs(result.outcome, ImportOutcome.CREATED)
        self.assertEqual(self.stored("suon-heo"), self.rib)

    def test_two_updates_of_one_dish_are_a_conflict(self):
        entry = DishEntry(self.rib.name, DishGroup.MEAT, 1, on_duplicate=UPDATE)
        with self.assertRaises(DuplicateDishesError):
            self.save(entry, entry)
        self.assertEqual(self.stored("suon-heo"), self.rib)

    def test_errors_name_the_place(self):
        for entry, field in (
            (DishEntry(" ", DishGroup.MEAT), "dishes[1].name"),
            (DishEntry("A", DishGroup.MEAT, portion_g=-1), "dishes[1].portion_g"),
            (DishEntry("A", DishGroup.MEAT, tier_ids=["ghost"]), "dishes[1].tier_ids"),
        ):
            with self.subTest(field), self.assertRaises(ValidationError) as caught:
                self.save(DishEntry("Được", DishGroup.MEAT), entry)
            self.assertEqual(caught.exception.field, field)

    def test_a_menu_has_a_size_limit(self):
        with self.assertRaises(ValidationError):
            self.save(*(DishEntry(f"M{n}", DishGroup.MEAT) for n in range(MAX_DISHES)))

    def test_a_csv_without_an_edible_share_says_so(self):
        menu = parse_csv_menu(
            b"ten_mon,nhom,gia_kg,gram_phan,ty_le_an_duoc\nA,thit,1,1,\nB,thit,1,1,50\nA,thit,1,1,\n"
        )
        rows = {dish.name: menu.rows[dish.id] for dish in menu.dishes}
        self.assertEqual((rows["A"].line, rows["A"].has_ratio), (2, False))
        self.assertTrue(rows["B"].has_ratio)
        self.assertEqual(menu.rows[menu.duplicates[0].id].line, 4)


if __name__ == "__main__":
    unittest.main()
