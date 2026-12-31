"""R0 examples use invented values, not the changing demo catalogue or field observations."""

import json
import sqlite3
from contextlib import closing
from http import HTTPStatus
from pathlib import Path
from unittest.mock import patch

from smart_buffet.modules.menu.models import Restaurant
from smart_buffet.shared.models import (
    AllergenGroup,
    AllergenStatus,
    Dish,
    DishGroup,
    PriceReference,
    Provenance,
    TicketTier,
)
from tests.test_api import CALCULATIONS, HEADER, ApiCase


def synthetic():
    # Two 100 g portions of the first dish are worth exactly the price of ticket A.
    known = {AllergenGroup.SESAME: AllergenStatus.NOT_REPORTED}

    def dish(key, price, answers):
        return Dish(
            key,
            key,
            DishGroup.MEAT,
            PriceReference(price, Provenance.ASSUMPTION),
            100,
            allergens=answers,
        )

    dishes = (
        dish("plain", 100_000, known),
        dish("unknown", 500_000, {}),
        dish("other", 150_000, known),
    )
    tiers = (
        TicketTier("a", "A", 20_000, ("plain",)),
        TicketTier("b", "B", 50_000, ("plain", "unknown", "other")),
    )
    return Restaurant("r", "Demo", dishes, tiers)


class ContractParity(ApiCase):
    def setUp(self):
        super().setUp()
        self.api.app.state.restaurants.add(synthetic())
        self.ticket = {
            "restaurant_id": "r",
            "tier_id": "a",
            "profile": {"capacity_g": 200, "allergens": ["sesame"]},
        }

    def test_frontend_uses_the_complete_live_contract(self):
        path = Path(__file__).resolve().parents[2] / "frontend/openapi.json"
        expected = json.loads(path.read_text("utf-8"))
        # FastAPI uses the host Python's HTTP reason phrases. Python 3.13 changed
        # these two. Check both the committed wording and the runtime wording.
        canonical = {413: "Content Too Large", 422: "Unprocessable Content"}
        for operations in expected["paths"].values():
            for operation in operations.values():
                for code, description in canonical.items():
                    response = operation["responses"][str(code)]
                    self.assertEqual(response["description"], description)
                    response["description"] = HTTPStatus(code).phrase
        self.assertEqual(expected, self.api.app.openapi())

    def test_all_styles_preserve_the_break_even_boundary_and_tier(self):
        data = self.ok("POST", "evaluations", json=self.ticket)["evaluations"]
        self.assertEqual([row["style"] for row in data], ["balanced", "max_value", "personalized"])
        for row in data:
            with self.subTest(style=row["style"]):
                self.assertEqual(
                    row["reference_value"], {"low": 9750, "base": 20000, "high": 37500}
                )
                self.assertEqual(row["margin"], 0)
                self.assertTrue(row["near_threshold"])
                self.assertEqual(row["verdict"], "leaning_worth_it")
                self.assertEqual(row["break_even_g"]["base"], 200)
                self.assertEqual(
                    [(i["dish_id"], i["portions"]) for i in row["menu"]], [("plain", 2)]
                )

    def test_verification_changes_the_question_and_recomputes_the_same_ticket(self):
        body = {**self.ticket, "tier_id": "b"}
        before = self.ok("POST", "advice", json=body)
        self.assertEqual(before["evaluation"]["verdict"], "insufficient_data")
        self.assertEqual(before["questions"][0]["topic"], "allergens")
        self.assertEqual(before["questions"][0]["dish_ids"], ["unknown"])
        self.assertNotIn("unknown", [i["dish_id"] for i in before["evaluation"]["menu"]])
        self.ok(
            "PUT",
            "restaurants/r/dishes/unknown/allergens/sesame",
            json={"status": "contains", "asked_name": "unknown", "asked_group": "meat"},
        )
        after = self.ok("POST", "advice", json=body)
        self.assertNotIn("allergens", [q["topic"] for q in after["questions"]])
        self.assertNotIn("unknown", [i["dish_id"] for i in after["evaluation"]["menu"]])
        self.assertNotEqual(after["evaluation"]["verdict"], "insufficient_data")

    def test_comparison_and_what_if_leave_the_original_ticket_intact(self):
        original = self.ok("POST", "advice", json=self.ticket)
        comparison = self.ok("POST", "comparisons", json={**self.ticket, "other_tier_id": "b"})
        self.assertEqual(comparison["outcome"], "insufficient_data")
        self.assertEqual(comparison["first"]["margin"], 0)
        self.assertEqual(comparison["second"]["margin"], -25_000)
        trial = self.ok("POST", "what-ifs", json={**self.ticket, "changes": {"capacity_g": 300}})
        self.assertEqual(trial["before"]["capacity_g"], 200)
        self.assertEqual(trial["after"]["capacity_g"], 300)
        self.assertEqual(self.ok("POST", "advice", json=self.ticket), original)

    def test_each_calculation_reads_one_menu_including_reference_styles(self):
        store = self.api.app.state.restaurants
        for route, extra in CALCULATIONS.items():
            if route == "comparisons":
                extra = {"other_tier_id": "b"}
            with self.subTest(route=route), patch.object(store, "get", wraps=store.get) as read:
                body = {**self.ticket, "style": "personalized", **extra}
                self.ok("POST", route, json=body)
                read.assert_called_once_with("r")

    def test_preview_then_duplicate_rejects_the_whole_batch(self):
        before = self.ok("GET", "restaurants/r")
        data = f"{HEADER}New,thit,100000,100\nPLAIN,thit,100000,100\n"
        preview = self.ok("POST", "menu-previews/csv", **self.upload(data.encode()))
        self.assertEqual(self.ok("GET", "restaurants/r"), before)
        batch = [{"name": d["name"], "group": d["group"]} for d in preview["dishes"]]
        self.assertEqual(len(batch), 2)
        self.error(
            "POST",
            "restaurants/r/dishes",
            409,
            "duplicate_dishes",
            "dishes",
            json={"dishes": batch},
        )
        self.assertEqual(self.ok("GET", "restaurants/r"), before)

    def test_calculations_never_commit_even_transient_profile_rows(self):
        # A dump after a request would miss an insert followed by a committed delete.
        with (
            closing(sqlite3.connect(self.database)) as db,
            self.assertLogs("smart_buffet", level="DEBUG") as logs,
        ):

            def version():
                return db.execute("PRAGMA data_version").fetchone()[0]

            original = version()
            for route, options in CALCULATIONS.items():
                if route == "comparisons":
                    options = {"other_tier_id": "b"}
                self.ok("POST", route, json={**self.ticket, **options})
                self.assertEqual(version(), original, route)
            bad = {
                **self.ticket,
                "profile": {"capacity_g": 200, "allergens": ["invalid-private-marker"]},
            }
            response = self.api.post("advice", json=bad)
            self.assertEqual(response.status_code, 422)
            self.assertNotIn("invalid-private-marker", response.text)
            self.assertEqual(version(), original)
        for token in ("invalid-private-marker", "sesame", "capacity_g"):
            self.assertNotIn(token, "\n".join(logs.output))
