"""Profile answers stay in memory. Only a restaurant's statement about a dish can be written."""

import logging
import sqlite3
from contextlib import closing
from dataclasses import replace
from unittest.mock import patch

from smart_buffet.modules.menu.repository import SqliteRestaurants
from smart_buffet.shared.errors import StorageBusyError, StorageError
from tests.test_api import CALCULATIONS, TICKET, ApiCase
from tests.test_contract_parity import synthetic

DISH = "restaurants/r/dishes/unknown"
ANSWER = f"{DISH}/allergens/sesame"
SAID = {"status": "not_reported", "asked_name": "unknown", "asked_group": "meat"}
GENERAL = ["precooked", "portion_limit", "price_includes"]
SECRET = "private-diner-qa-75139"
PRIVATE = {
    "capacity_g": 437,
    "allergens": ["lupin"],
    "stars": {"muc": 5},
    "avoided_dish_ids": ["ghe"],
}


class ProfileQA(ApiCase):
    def setUp(self):
        super().setUp()
        self.store = self.api.app.state.restaurants
        self.store.add(synthetic())

    def dump(self):
        with closing(sqlite3.connect(self.database)) as connection:
            return "\n".join(connection.iterdump())

    def test_general_answers_remove_only_the_requested_topics_for_one_request(self):
        before = self.ok("POST", "advice", json=TICKET)
        topics = [q["topic"] for q in before["questions"]]
        self.assertEqual(set(topics), set(GENERAL))
        for answered in ([GENERAL[0]], GENERAL[1:], GENERAL, [GENERAL[0]] * 2):
            with self.subTest(answered=answered):
                after = self.ok("POST", "advice", json={**TICKET, "answered": answered})
                self.assertEqual(
                    after["questions"],
                    [q for q in before["questions"] if q["topic"] not in answered],
                )
                self.assertEqual(after["evaluation"], before["evaluation"])
        self.assertEqual(before, self.ok("POST", "advice", json=TICKET))

    def test_general_answers_cannot_suppress_ingredient_checks(self):
        body = {
            "restaurant_id": "r",
            "tier_id": "b",
            "profile": {"capacity_g": 200, "allergens": ["sesame"]},
        }
        advice = self.ok("POST", "advice", json={**body, "answered": GENERAL})
        self.assertEqual([q["topic"] for q in advice["questions"]], ["allergens"])
        self.assertEqual(advice["questions"][0]["dish_ids"], ["unknown"])
        self.error(
            "POST",
            "advice",
            422,
            "validation_error",
            "answered[0]",
            json={**body, "answered": ["allergens"]},
        )

    def test_recompute_next_question_and_eligibility_after_each_answer(self):
        # Use two unverified dishes with different values to force a deterministic order.
        menu = synthetic()
        dishes = tuple(replace(d, allergens={}) if d.id == "other" else d for d in menu.dishes)
        self.store.add(replace(menu, id="two", name="Two unknowns", dishes=dishes))
        ticket = {
            "restaurant_id": "two",
            "tier_id": "b",
            "profile": {"capacity_g": 200, "allergens": ["sesame"]},
        }

        def current():
            result = self.ok("POST", "advice", json=ticket)
            return result["questions"], {item["dish_id"] for item in result["evaluation"]["menu"]}

        questions, chosen = current()
        self.assertEqual(questions[0]["dish_ids"], ["unknown"])
        self.assertFalse(chosen & {"unknown", "other"})
        self.ok("PUT", ANSWER.replace("/r/", "/two/"), json={**SAID, "status": "unanswered"})
        questions, chosen = current()
        self.assertEqual(questions[0]["dish_ids"], ["other"])
        self.assertFalse(chosen & {"unknown", "other"})
        self.ok(
            "PUT",
            "restaurants/two/dishes/other/allergens/sesame",
            json={**SAID, "asked_name": "other"},
        )
        questions, chosen = current()
        self.assertFalse(any("allergens" in q["topic"] for q in questions))
        self.assertIn("other", chosen)
        self.assertNotIn("unknown", chosen)

    def test_old_name_or_group_is_rejected_without_a_partial_write(self):
        for change in ({"name": "Edited dish"}, {"name": "unknown", "group": "dimsum"}):
            with self.subTest(change=change):
                self.ok("PATCH", DISH, json=change)
                before = self.dump()
                self.error("PUT", ANSWER, 409, "conflict", json=SAID)
                self.assertEqual(self.dump(), before)

    def test_a_conflicting_answer_never_erases_a_known_ingredient(self):
        self.ok("PUT", ANSWER, json={**SAID, "status": "contains"})
        before = self.dump()
        for status in ("not_reported", "unanswered"):
            self.error("PUT", ANSWER, 409, "conflict", json={**SAID, "status": status})
            self.assertEqual(self.dump(), before)

    def test_only_one_restaurant_statement_is_saved(self):
        before = self.dump()
        with patch.object(self.store, "update", wraps=self.store.update) as write:
            response = self.api.put(ANSWER, json={**SAID, "profile": PRIVATE})
            self.assertEqual(response.status_code, 422)
            self.assertNotIn("lupin", response.text)
            write.assert_not_called()
            self.assertEqual(before, self.dump())
            with self.assertLogs("smart_buffet", logging.INFO) as records:
                saved = self.api.put(ANSWER, json=SAID)
            write.assert_called_once()
        self.assertEqual(saved.status_code, 200)
        self.assertEqual(saved.headers["cache-control"], "no-store")
        self.assertNotIn("sesame", "\n".join(records.output))
        self.assertEqual(saved.json()["allergens"], {"sesame": "not_reported"})
        with closing(sqlite3.connect(self.database)) as db:
            self.assertEqual(
                db.execute(
                    "SELECT restaurant_id,dish_id,allergen,status FROM dish_allergens WHERE restaurant_id='r' AND dish_id='unknown'"
                ).fetchall(),
                [("r", "unknown", "sesame", "not_reported")],
            )
        self.assertNotIn("lupin", self.dump())

    def test_calculations_send_only_the_restaurant_id_to_storage(self):
        before = self.dump()
        with (
            patch.object(self.store, "get", wraps=self.store.get) as read,
            patch.object(self.store, "update") as write,
        ):
            for route, extra in CALCULATIONS.items():
                with (
                    self.subTest(route=route),
                    self.assertLogs("smart_buffet", logging.INFO) as logs,
                ):
                    response = self.api.post(route, json={**TICKET, **extra, "profile": PRIVATE})
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(response.headers["cache-control"], "no-store")
                    self.assertEqual(
                        str(response.request.url), f"http://127.0.0.1:8000/api/v1/{route}"
                    )
                read.assert_called_once_with("mau")
                read.reset_mock()
                text = "\n".join(logs.output)
                for token in ("lupin", "ghe", "muc", "capacity_g", "stars"):
                    self.assertNotIn(token, text)
            write.assert_not_called()
        self.assertEqual(before, self.dump())

    def test_storage_exceptions_never_echo_data_in_logs_or_responses(self):
        before = self.dump()
        for operation in ("get", "update"):
            for failure, code in [
                (StorageError, "storage_unavailable"),
                (StorageBusyError, "storage_busy"),
                (TimeoutError, "storage_busy"),
            ]:
                with (
                    self.subTest(operation=operation, failure=failure),
                    patch.object(self.store, operation, side_effect=failure(SECRET)),
                    self.assertLogs("smart_buffet", logging.INFO) as logs,
                ):
                    if operation == "get":
                        response = self.api.post("advice", json={**TICKET, "profile": PRIVATE})
                    else:
                        response = self.api.put(ANSWER, json=SAID)
                    self.assertEqual(response.status_code, 503)
                    self.assertEqual(response.json()["error"]["code"], code)
                    if code == "storage_busy":
                        self.assertEqual(response.headers["retry-after"], "1")
                    self.assertEqual(response.headers["cache-control"], "no-store")
                    for token in (SECRET, "lupin", "ghe", "muc"):
                        self.assertNotIn(token, response.text + "\n".join(logs.output))
        self.assertEqual(self.dump(), before)

    def test_sqlite_failure_during_a_write_leaves_no_answer_or_private_diagnostic(self):
        # Abort after the insert, rather than before starting the transaction.
        with closing(sqlite3.connect(self.database)) as db:
            db.execute("""
                CREATE TRIGGER refuse_answer AFTER INSERT ON dish_allergens
                BEGIN SELECT RAISE(ABORT, 'private-diner-qa-75139'); END
            """)
        before = self.dump()
        with self.assertLogs("smart_buffet", logging.INFO) as records:
            response = self.api.put(ANSWER, json=SAID)
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["error"]["code"], "storage_unavailable")
        self.assertNotIn(SECRET, response.text + "\n".join(records.output))
        self.assertEqual(self.dump(), before)

    def test_real_write_timeout_rolls_back_and_allows_retry(self):
        self.api.app.state.restaurants = SqliteRestaurants(self.database, busy_timeout_s=0.01)
        before = self.dump()
        with closing(sqlite3.connect(self.database)) as writer:
            writer.execute("BEGIN IMMEDIATE")
            response = self.api.put(ANSWER, json=SAID)
            self.assertEqual(response.status_code, 503)
            self.assertEqual(response.json()["error"]["code"], "storage_busy")
            self.assertEqual(response.headers["retry-after"], "1")
        self.assertEqual(before, self.dump())
        self.ok("PUT", ANSWER, json=SAID)

    def test_private_keys_are_not_reflected_even_if_they_match_schema_fields(self):
        self.error(
            "POST",
            "advice",
            422,
            "validation_error",
            "profile",
            json={**TICKET, "profile": {**PRIVATE, "status": SECRET}},
        )
        for key in (SECRET, "name", "status"):
            profile = {**PRIVATE, "stars": {key: 9}}
            with self.assertLogs("smart_buffet", logging.INFO) as logs:
                error = self.error(
                    "POST",
                    "advice",
                    422,
                    "validation_error",
                    "profile.stars",
                    json={**TICKET, "profile": profile},
                )
            self.assertNotIn(SECRET, str(error) + "\n".join(logs.output))
