"""The real application over HTTP messages, with a real SQLite file. Nothing is mocked."""

import asyncio
import importlib.util
import json
import logging
import os
import re
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

if importlib.util.find_spec("fastapi") is None and "CI" not in os.environ:
    raise unittest.SkipTest("the API needs: pip install -e '.[api,dev]'")

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core import website
from app.core.settings import Settings
from app.main import MAX_BODY_BYTES, create_app
from examples.api_demo import run_demo
from tests.support import CATALOG

HEADER = "ten_mon,nhom,gia_kg,gram_phan\n"
TICKET = {"restaurant_id": "mau", "tier_id": "premium", "profile": {"capacity_g": 450}}
CALCULATIONS = {
    "advice": {},
    "evaluations": {},
    "comparisons": {"other_tier_id": "standard"},
    "what-ifs": {"changes": {"capacity_g": 300}},
}
ENDPOINTS = {
    ("get", "/health"),
    ("get", "/restaurants"),
    ("post", "/restaurants"),
    ("get", "/restaurants/{restaurant_id}"),
    ("post", "/restaurants/{restaurant_id}/tiers"),
    ("post", "/restaurants/{restaurant_id}/dishes"),
    ("patch", "/restaurants/{restaurant_id}/dishes/{dish_id}"),
    ("delete", "/restaurants/{restaurant_id}/dishes/{dish_id}"),
    ("put", "/restaurants/{restaurant_id}/dishes/{dish_id}/allergens/{group}"),
    ("post", "/menu-previews/csv"),
    ("post", "/advice"),
    ("post", "/evaluations"),
    ("post", "/comparisons"),
    ("post", "/what-ifs"),
}


class ApiCase(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.database = Path(folder.name) / "test.sqlite3"
        self.api = self.start()

    def start(self, client="127.0.0.1", **options):
        app = create_app(Settings(database=self.database))
        api = TestClient(
            app, base_url="http://127.0.0.1:8000/api/v1/", client=(client, 50000), **options
        )
        api.__enter__()
        self.addCleanup(api.__exit__, None, None, None)
        return api

    def ok(self, method, path, status=200, **options):
        response = self.api.request(method, path, **options)
        self.assertEqual(response.status_code, status, response.text)
        return response.json() if response.content else None

    def error(self, method, path, status, code, field=None, **options):
        error = self.ok(method, path, status, **options)["error"]
        self.assertEqual((error["code"], error["field"]), (code, field), error)
        return error

    def upload(self, content, name="menu.csv", kind="text/csv"):
        return {"files": {"file": (name, content, kind)}}


class Contract(ApiCase):
    def test_exactly_the_approved_endpoints_exist(self):
        spec = self.ok("GET", "http://127.0.0.1:8000/openapi.json")
        found = {
            (method, path.removeprefix("/api/v1"))
            for path, methods in spec["paths"].items()
            for method in methods
        }
        self.assertEqual(found, ENDPOINTS)
        for path, methods in spec["paths"].items():
            for method, operation in methods.items():
                with self.subTest(path=path, method=method):
                    self.assertTrue(operation["summary"])
                    success = next(v for k, v in operation["responses"].items() if k < "3")
                    if method != "delete":
                        schema = success["content"]["application/json"]["schema"]
                        self.assertIn("$ref", schema)
                    problem = operation["responses"]["422"]["content"]["application/json"]
                    self.assertTrue(problem["schema"]["$ref"].endswith("/ErrorOut"))

    def test_documentation_opens_and_its_examples_work(self):
        page = self.api.get("http://127.0.0.1:8000/docs")
        self.assertEqual(page.status_code, 200)
        policy = page.headers["content-security-policy"]
        self.assertIn("connect-src 'self';", policy)
        for address in re.findall(r"https://[^\"' ]+", page.text):
            self.assertIn(address, policy)
            self.assertRegex(address, r"@\d+\.\d+\.\d+/")
            tag = next(t for t in re.findall(r"<[^>]+>", page.text) if address in t)
            self.assertRegex(tag, r'integrity="sha256-[A-Za-z0-9+/]{43}="')
            self.assertIn('crossorigin="anonymous"', tag)
        spec = self.ok("GET", "http://127.0.0.1:8000/openapi.json")
        for path, body in (
            ("advice", "AdviceIn"),
            ("evaluations", "EvaluationsIn"),
            ("comparisons", "ComparisonIn"),
            ("what-ifs", "WhatIfIn"),
            ("restaurants/mau/dishes", "DishesIn"),
        ):
            for example in spec["components"]["schemas"][body]["examples"]:
                self.ok("POST", path, json=example)

    def test_answers_equal_the_command_line(self):
        import contextlib
        import io

        from app.cli import main

        for arguments, path, extra in (
            (["evaluate"], "advice", {}),
            (["compare"], "comparisons", {"other_tier_id": "standard"}),
            (["what-if", "--to-capacity", "300"], "what-ifs", {"changes": {"capacity_g": 300}}),
        ):
            for style in ("max_value", "balanced", "personalized"):
                output = io.StringIO()
                with contextlib.redirect_stdout(output):
                    main([*arguments, "--style", style, "--allergen", "crustaceans", "--json"])
                profile = {"capacity_g": 450, "allergens": ["crustaceans"]}
                body = {**TICKET, "profile": profile, "style": style, **extra}
                self.assertEqual(self.ok("POST", path, json=body), json.loads(output.getvalue()))

    def test_three_styles_and_two_break_even_points(self):
        result = self.ok("POST", "evaluations", json=TICKET)
        self.assertEqual(
            [e["style"] for e in result["evaluations"]], ["balanced", "max_value", "personalized"]
        )
        for evaluation in result["evaluations"]:
            self.assertLessEqual(
                evaluation["first_break_even_g"]["base"], evaluation["break_even_g"]["base"]
            )
        advice = self.ok("POST", "advice", json=TICKET)
        self.assertEqual(advice["evaluation"], result["evaluations"][0])
        self.assertEqual(advice["other_styles"][0]["style"], "max_value")

    def test_calculations_change_nothing(self):
        before = self.dump()
        for path, extra in CALCULATIONS.items():
            self.ok("POST", path, json={**TICKET, **extra})
        self.assertEqual(self.dump(), before)

    def dump(self):
        with closing(sqlite3.connect(self.database)) as connection:
            return list(connection.iterdump())


class Flow(ApiCase):
    def test_the_demo_runs_from_start_to_restart(self):
        with tempfile.TemporaryDirectory() as folder:
            said = []
            run_demo(Path(folder) / "demo.sqlite3", said.append)
        self.assertTrue(said[-1].startswith("14."))

    def test_data_survives_a_restart_and_samples_are_not_reset(self):
        self.ok("DELETE", "restaurants/mau/dishes/ghe", 204)
        before = self.ok("GET", "restaurants/mau")
        self.api = self.start()
        self.assertEqual(self.ok("GET", "restaurants/mau"), before)

    def test_pages(self):
        for name in ("A", "B", "C"):
            self.ok("POST", "restaurants", 201, json={"name": name})
        page = self.ok("GET", "restaurants?limit=2&offset=1")
        self.assertEqual((page["total"], [r["name"] for r in page["items"]]), (5, ["B", "C"]))
        self.error("GET", "restaurants?limit=101", 422, "validation_error", "limit")

    def test_created_restaurant_can_be_followed(self):
        response = self.api.post("restaurants", json={"name": "Mới"})
        followed = self.api.get(f"http://127.0.0.1:8000{response.headers['location']}")
        self.assertEqual(followed.json(), response.json())

    def test_restaurants_do_not_share_dishes(self):
        other = self.ok("GET", "restaurants/chua-hoi")
        self.ok("PATCH", "restaurants/mau/dishes/ghe", json={"price_per_kg": 1})
        address = "restaurants/mau/dishes/suon-heo/allergens/milk"
        self.ok("PUT", address, json={"status": "not_reported"})
        self.assertEqual(self.ok("GET", "restaurants/chua-hoi"), other)
        mine = self.ok("POST", "restaurants", 201, json={"name": "Riêng"})["id"]
        self.error("PATCH", f"restaurants/{mine}/dishes/ghe", 404, "not_found", json={"name": "X"})
        self.error("DELETE", f"restaurants/{mine}/dishes/ghe", 404, "not_found")
        body = {"name": "Vé", "list_price": 1, "dish_ids": ["ghe"]}
        self.error(
            "POST", f"restaurants/{mine}/tiers", 422, "validation_error", "dish_ids", json=body
        )

    def test_duplicates_are_reported_then_decided(self):
        rib = next(d for d in CATALOG.restaurants[0].dishes if d.id == "suon-heo")
        entry = {"name": rib.name, "group": "dimsum"}
        path = "restaurants/mau/dishes"
        before = self.ok("GET", "restaurants/mau")
        error = self.error(
            "POST", path, 409, "duplicate_dishes", "dishes", json={"dishes": [entry]}
        )
        self.assertEqual(error["conflicts"][0]["existing_dish_id"], "suon-heo")
        self.assertIn("crustaceans", error["conflicts"][0]["answers_to_ask_again"])
        self.ok("POST", path, json={"dishes": [{**entry, "on_duplicate": "skip"}]})
        self.assertEqual(self.ok("GET", "restaurants/mau"), before)
        result = self.ok("POST", path, json={"dishes": [{**entry, "on_duplicate": "update"}]})
        self.assertEqual(result["results"][0]["outcome"], "updated")
        dish = next(d for d in self.ok("GET", "restaurants/mau")["dishes"] if d["id"] == "suon-heo")
        self.assertEqual((dish["group"], dish["allergens"]), ("dimsum", {}))


class AllergySafety(ApiCase):
    def advice(self, restaurant_id="chua-hoi"):
        profile = {"capacity_g": 450, "allergens": ["crustaceans"], "stars": {"ghe": 5}}
        return self.ok(
            "POST", "advice", json={**TICKET, "restaurant_id": restaurant_id, "profile": profile}
        )

    def test_unverified_dishes_never_reach_a_menu(self):
        advice = self.advice()
        self.assertEqual(advice["evaluation"]["verdict"], "insufficient_data")
        self.assertEqual(advice["evaluation"]["menu"], [])
        self.assertIsNone(advice["evaluation"]["reference_value"])
        self.assertEqual(advice["questions"][0]["topic"], "allergens")

    def test_an_answer_changes_the_next_question(self):
        first = self.advice()["questions"][0]["dish_ids"][0]
        address = f"restaurants/chua-hoi/dishes/{first}/allergens/crustaceans"
        self.ok("PUT", address, json={"status": "not_reported"})
        after = self.advice()
        self.assertNotIn(first, after["questions"][0]["dish_ids"])
        self.assertEqual({i["dish_id"] for i in after["evaluation"]["menu"]}, {first})

    def test_shellfish_cannot_be_talked_away(self):
        address = "restaurants/mau/dishes/ghe/allergens/crustaceans"
        for status in ("not_reported", "unanswered"):
            self.error("PUT", address, 409, "conflict", json={"status": status})
        self.ok("PATCH", "restaurants/mau/dishes/ghe", json={"group": "dimsum", "name": "Há cảo"})
        self.error("PUT", address, 409, "conflict", json={"status": "not_reported"})
        reasons = {
            d["dish_id"]: d["reason"] for d in self.advice("mau")["evaluation"]["not_usable"]
        }
        self.assertEqual(reasons["ghe"], "contains_allergen")

    def test_a_late_answer_does_not_stick_to_a_renamed_dish(self):
        path = "restaurants/mau/dishes/suon-heo"
        dishes = self.ok("GET", "restaurants/mau")["dishes"]
        old = next(d for d in dishes if d["id"] == "suon-heo")
        answer = {
            "status": "not_reported",
            "asked_name": old["name"],
            "asked_group": old["group"],
        }
        self.ok("PUT", f"{path}/allergens/crustaceans", json=answer)
        self.ok("PATCH", path, json={"name": "Sườn sốt tôm"})
        self.error("PUT", f"{path}/allergens/crustaceans", 409, "conflict", json=answer)

    def test_unverified_is_not_an_answer(self):
        address = "restaurants/mau/dishes/suon-heo/allergens/crustaceans"
        self.error("PUT", address, 422, "validation_error", "status", json={"status": "unverified"})


class BadInput(ApiCase):
    def test_missing_things(self):
        for method, path, body in (
            ("GET", "restaurants/nope", None),
            ("POST", "restaurants/nope/tiers", {"name": "V", "list_price": 1}),
            ("POST", "restaurants/nope/dishes", {"dishes": [{"name": "A", "group": "meat"}]}),
            ("DELETE", "restaurants/mau/dishes/nope", None),
            ("PUT", "restaurants/mau/dishes/nope/allergens/milk", {"status": "contains"}),
            ("POST", "advice", {**TICKET, "restaurant_id": "nope"}),
            ("POST", "evaluations", {**TICKET, "tier_id": "nope"}),
            ("GET", "nowhere", None),
        ):
            with self.subTest(path):
                self.error(method, path, 404, "not_found", json=body)
        self.error("DELETE", "restaurants", 405, "method_not_allowed")

    def test_names_must_be_unique(self):
        name = CATALOG.restaurants[0].name.upper()
        self.error("POST", "restaurants", 409, "conflict", json={"name": name})
        tier = {"name": CATALOG.restaurants[0].tiers[0].name, "list_price": 1}
        self.error("POST", "restaurants/mau/tiers", 409, "conflict", json=tier)
        crab = next(d.name for d in CATALOG.restaurants[0].dishes if d.id == "cua")
        self.error("PATCH", "restaurants/mau/dishes/ghe", 409, "conflict", json={"name": crab})

    def test_wrong_values(self):
        def profile(**changes):
            return "advice", {**TICKET, "profile": {"capacity_g": 450, **changes}}

        dish = {"name": "A", "group": "meat"}
        for (path, body), field in (
            (profile(capacity_g=149), "profile.capacity_g"),
            (profile(capacity_g=801), "profile.capacity_g"),
            (profile(capacity_g="450"), "profile.capacity_g"),
            (profile(capacity_g=True), "profile.capacity_g"),
            (profile(capacity_g=450.5), "profile.capacity_g"),
            (profile(allergens=["tomato"]), "profile.allergens[0]"),
            (profile(stars={"muc": 6}), "profile.stars"),
            (profile(stars={"muc": 2.5}), "profile.stars"),
            (profile(avoided_dish_ids=["nope"]), "profile"),
            (profile(surprise=1), "profile"),
            (("advice", {**TICKET, "answered": ["allergens"]}), "answered[0]"),
            (("comparisons", {**TICKET, "other_tier_id": "premium"}), "other_tier_id"),
            (("what-ifs", {**TICKET, "changes": {"payable_price": 0}}), "changes.payable_price"),
            (("restaurants", {"name": " \u200b "}), "name"),
            (("restaurants", {"name": "x" * 201}), "name"),
            (("restaurants/mau/tiers", {"name": "V", "list_price": 1.5}), "list_price"),
            (("restaurants/mau/dishes", {"dishes": []}), "dishes"),
            (("restaurants/mau/dishes", {"dishes": [dish] * 501}), "dishes"),
            (
                ("restaurants/mau/dishes", {"dishes": [{**dish, "portion_g": 0}]}),
                "dishes[0].portion_g",
            ),
            (
                ("restaurants/mau/dishes", {"dishes": [{**dish, "tier_ids": ["x"]}]}),
                "dishes[0].tier_ids",
            ),
        ):
            with self.subTest(field=field, path=path):
                self.error("POST", path, 422, "validation_error", field, json=body)

    def test_a_patch_must_say_something(self):
        for body in ({}, {"name": None}, {"edible_ratio": None}, {"name": "A", "group": None}):
            with self.subTest(body):
                path = "restaurants/mau/dishes/ghe"
                self.error("PATCH", path, 422, "validation_error", json=body)

    def test_a_patch_keeps_changes_or_erases(self):
        path = "restaurants/mau/dishes/ghe"
        before = self.ok("GET", "restaurants/mau")
        old = next(d for d in before["dishes"] if d["id"] == "ghe")
        dish = self.ok("PATCH", path, json={"price_per_kg": 700_000})
        self.assertEqual(dish["precooked_price"], old["precooked_price"])
        self.assertEqual(dish["price"]["provenance"], "user")
        dish = self.ok("PATCH", path, json={"precooked_price_per_kg": 360_000})
        self.assertEqual(dish["precooked_price"]["price_per_kg"], 360_000)
        self.assertEqual(dish["price"]["price_per_kg"], 700_000)
        dish = self.ok("PATCH", path, json={"precooked_price_per_kg": None, "portion_g": None})
        self.assertIsNone(dish["precooked_price"])
        self.assertIsNone(dish["portion_g"])
        self.assertEqual(dish["price"]["price_per_kg"], 700_000)
        after = self.ok("GET", "restaurants/mau")
        self.assertEqual(next(d for d in after["dishes"] if d["id"] == "ghe"), dish)

    def test_precooked_price_can_be_entered_and_updated_by_import(self):
        path = "restaurants/mau/dishes"
        entry = {"name": "Tôm hấp", "group": "crustacean", "precooked_price_per_kg": 200_000}
        dish_id = self.ok("POST", path, json={"dishes": [entry]})["results"][0]["dish_id"]

        def stored():
            return next(
                d for d in self.ok("GET", "restaurants/mau")["dishes"] if d["id"] == dish_id
            )

        self.assertEqual(stored()["precooked_price"]["price_per_kg"], 200_000)
        self.assertIsNone(stored()["price"])
        priced = {"name": "Tôm hấp", "group": "crustacean", "price_per_kg": 300_000}
        update = {"dishes": [{**priced, "on_duplicate": "update"}]}
        result = self.ok("POST", path, json=update)["results"][0]
        self.assertEqual(result["changed"], ["price_per_kg"])
        self.assertEqual(stored()["precooked_price"]["price_per_kg"], 200_000)
        for wrong in (0, -1, 1.5, "200000", True):
            with self.subTest(wrong):
                self.error(
                    "PATCH",
                    f"{path}/{dish_id}",
                    422,
                    "validation_error",
                    "precooked_price_per_kg",
                    json={"precooked_price_per_kg": wrong},
                )

    def test_errors_and_contract_tell_what_can_be_erased(self):
        path = "restaurants/mau/dishes/ghe"
        error = self.error("PATCH", path, 422, "validation_error", json={"edible_ratio": None})
        self.assertIn("edible_ratio", error["message"])
        self.error("PATCH", path, 422, "validation_error", content=b"{")
        spec = self.ok("GET", "http://127.0.0.1:8000/openapi.json")
        fields = spec["components"]["schemas"]["DishPatch"]["properties"]
        erasable = {n for n, f in fields.items() if {"type": "null"} in f["anyOf"]}
        self.assertEqual(
            erasable, {"price_per_kg", "precooked_price_per_kg", "portion_g", "max_portions"}
        )

    def test_the_live_price_note_only_shows_when_it_is_true(self):
        body = {**TICKET, "style": "max_value", "profile": {"capacity_g": 800}}

        def warned():
            notes = self.ok("POST", "advice", json=body)["evaluation"]["notes"]
            return any("hàng hấp sẵn" in note for note in notes)

        self.assertTrue(warned())
        for dish in ("ghe", "cua"):
            self.ok(
                "PATCH", f"restaurants/mau/dishes/{dish}", json={"precooked_price_per_kg": 900_000}
            )
        self.assertFalse(warned())

    def test_unreadable_bodies(self):
        headers = {"content-type": "application/json"}
        for content in (b"{", b"", b"[" * 100_000, b'{"name": NaN}', b"\xff\xfe"):
            with self.subTest(content[:5]):
                response = self.api.post("restaurants", content=content, headers=headers)
                self.assertIn(response.status_code, (400, 422), response.text)
                self.assertIn("error", response.json())

    def test_csv_preview(self):
        content = f"{HEADER}Bò,thit,300000,80\nSai,rồng,1,1\nBÒ,thit,1,1\nThiếu cột\n"
        preview = self.ok("POST", "menu-previews/csv", **self.upload(content.encode()))
        self.assertEqual([d["name"] for d in preview["dishes"]], ["Bò"])
        self.assertIsNone(preview["dishes"][0]["edible_ratio"])
        self.assertEqual([e["line"] for e in preview["errors"]], [3, 5])
        self.assertEqual(preview["duplicates"], [{"line": 4, "name": "BÒ"}])

    def test_csv_files_that_are_refused(self):
        path = "menu-previews/csv"
        for content in (b"", b"a,b\n", HEADER.encode("utf-16"), b"\x00\xff\x00", b'"open'):
            with self.subTest(content[:5]):
                self.ok("POST", path, 422, **self.upload(content))
        big = HEADER.encode() + b"x" * (2 * 1024 * 1024)
        self.error("POST", path, 413, "payload_too_large", **self.upload(big))
        image = self.upload(b"\x89PNG", "menu.png", "image/png")
        self.error("POST", path, 415, "unsupported_media_type", **image)
        self.error("POST", path, 422, "validation_error", "file")


class Guard(ApiCase):
    def test_too_large_with_and_without_a_declared_length(self):
        def pieces():
            for _ in range(MAX_BODY_BYTES // 1000 + 2):
                yield b" " * 1000

        body = b" " * (MAX_BODY_BYTES + 1)
        for content in (body, pieces()):
            self.error("POST", "restaurants", 413, "payload_too_large", content=content)

    def test_other_web_sites_cannot_write(self):
        count = self.ok("GET", "restaurants")["total"]
        for headers in (
            {"origin": "https://evil.example"},
            {"origin": "null"},
            {"origin": "http://127.0.0.1:9999"},
            {"origin": "http://localhost:8000"},
            {"sec-fetch-site": "cross-site"},
            {"sec-fetch-site": "same-site"},
        ):
            with self.subTest(headers):
                self.error(
                    "POST",
                    "restaurants",
                    403,
                    "cross_site_request",
                    json={"name": "Xấu"},
                    headers=headers,
                )
        self.assertEqual(self.ok("GET", "restaurants")["total"], count)
        same = {"origin": "http://127.0.0.1:8000", "sec-fetch-site": "same-origin"}
        self.ok("POST", "restaurants", 201, json={"name": "Tốt"}, headers=same)

    def test_foreign_names_for_this_computer(self):
        for host in ("evil.example", "evil.example:8000", "127.0.0.1.evil.example", ""):
            with self.subTest(host):
                headers = {"host": host}
                self.error("GET", "restaurants", 403, "invalid_host", headers=headers)
        self.ok("GET", "restaurants", headers={"host": "localhost:8000"})

    def test_other_computers_are_refused(self):
        for header in ("X-Forwarded-For", "Forwarded"):
            self.error("GET", "restaurants", 403, "not_local", headers={header: "x"})
        self.api = self.start(client="192.168.1.20")
        self.error("GET", "restaurants", 403, "not_local")

    def test_behind_the_gateway_only_its_own_socket_is_trusted(self):
        socket = Path("/private-folder/core.sock")
        app = create_app(Settings(database=self.database, gateway_socket=socket))
        behind = (None, (str(socket), None))
        port = ("127.0.0.1", 8000)
        plain = {"host": "127.0.0.1:8000"}
        for (client, server), headers, method, expected in (
            (behind, plain, "GET", None),
            (behind, {"host": "localhost:8000"}, "GET", None),
            ((None, None), plain, "GET", "not_local"),
            ((None, port), plain, "GET", "not_local"),
            ((None, ("/other/core.sock", None)), plain, "GET", "not_local"),
            ((None, (str(socket), 8000)), plain, "GET", "not_local"),
            ((("127.0.0.1", 5), port), plain, "GET", "not_local"),
            ((("127.0.0.1", 5), (str(socket), None)), plain, "GET", "not_local"),
            (behind, plain | {"x-forwarded-for": "127.0.0.1"}, "GET", "not_local"),
            (behind, plain | {"forwarded": "for=127.0.0.1"}, "GET", "not_local"),
            (behind, {"host": "evil.example"}, "GET", "invalid_host"),
            (behind, plain | {"origin": "https://evil.example"}, "POST", "cross_site_request"),
            (behind, plain | {"sec-fetch-site": "cross-site"}, "POST", "cross_site_request"),
        ):
            with self.subTest(client=client, server=server, headers=headers):
                status, error = self.ask(app, client, server, headers, method)
                self.assertEqual(error, expected)
                self.assertEqual(status == 403, expected is not None)

    def test_without_the_gateway_a_missing_client_is_refused(self):
        app = create_app(Settings(database=self.database))
        for server in (None, ("/private-folder/core.sock", None), ("127.0.0.1", 8000)):
            with self.subTest(server):
                answer = self.ask(app, None, server, {"host": "127.0.0.1:8000"}, "GET")
                self.assertEqual(answer, (403, "not_local"))

    def ask(self, app, client, server, headers, method):
        """The server's own description of a connection, which a test client cannot make up."""
        scope = {
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": method,
            "scheme": "http",
            "path": "/openapi.json",
            "raw_path": b"/openapi.json",
            "query_string": b"",
            "root_path": "",
            "headers": [(name.encode(), value.encode()) for name, value in headers.items()],
            "client": client,
            "server": server,
        }
        sent = []

        async def receive():
            return {"type": "http.request", "body": b"", "more_body": False}

        async def send(message):
            sent.append(message)

        asyncio.run(app(scope, receive, send))
        body = json.loads(b"".join(m.get("body", b"") for m in sent[1:]))
        return sent[0]["status"], body.get("error", {}).get("code")

    def test_answers_are_not_kept_or_shared(self):
        response = self.api.post("advice", json=TICKET, headers={"origin": "http://127.0.0.1:8000"})
        self.assertEqual(response.headers["cache-control"], "no-store")
        self.assertNotIn("access-control-allow-origin", response.headers)


class Website(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.build = Path(folder.name) / "web"
        app = FastAPI()
        website.install(app, self.build)
        self.web = TestClient(app)

    def test_build_is_served_with_a_strict_policy_and_nothing_else(self):
        self.assertEqual(self.web.get("/").status_code, 503)
        (self.build / "assets").mkdir(parents=True)
        (self.build / "index.html").write_text("<title>SBO</title>", "utf-8")
        (self.build / "assets" / "app-1a2b.js").write_text("1", "utf-8")
        (self.build / "secret.txt").write_text("x", "utf-8")
        page = self.web.get("/")
        self.assertIn("SBO", page.text)
        policy = page.headers["content-security-policy"]
        self.assertIn("script-src 'self';", policy)
        self.assertIn("connect-src 'self';", policy)
        script = self.web.get("/assets/app-1a2b.js")
        self.assertIn("immutable", script.headers["cache-control"])
        for path in ("/secret.txt", "/assets/../secret.txt", "/assets/%2e%2e/secret.txt"):
            self.assertEqual(self.web.get(path).status_code, 404)

    def test_the_page_itself_is_not_cached_and_unknown_addresses_stay_json(self):
        with tempfile.TemporaryDirectory() as folder:
            app = create_app(Settings(database=Path(folder) / "t.sqlite3"))
            local = {"base_url": "http://127.0.0.1:8000", "client": ("127.0.0.1", 5)}
            with TestClient(app, **local) as web:
                self.assertEqual(web.get("/").headers["cache-control"], "no-store")
                for path in ("/api/v1/nowhere", "/nowhere", "/assets/nowhere.js"):
                    self.assertEqual(web.get(path).json()["error"]["code"], "not_found")


class Privacy(ApiCase):
    SECRET = "khong-duoc-lo-ra-7391"

    def setUp(self):
        super().setUp()
        self.records = []
        handler = logging.Handler(level=logging.DEBUG)
        handler.emit = lambda record: self.records.append(logging.Formatter().format(record))
        root = logging.getLogger()
        level = root.level
        root.addHandler(handler)
        root.setLevel(logging.INFO)
        self.addCleanup(root.setLevel, level)
        self.addCleanup(root.removeHandler, handler)

    def log(self):
        # The test client's own library logs the address it calls; the server does not.
        return "\n".join(r for r in self.records if "HTTP Request" not in r)

    def test_result_fields_cannot_authorize_echoing_profile_keys(self):
        profile = {"capacity_g": 450, "stars": {"verdict": 9}}
        response = self.api.post("advice", json={**TICKET, "profile": profile})
        self.assertEqual(response.status_code, 422)
        self.assertEqual(response.json()["error"]["field"], "profile.stars")
        self.assertNotIn("verdict", self.log())

    def test_errors_do_not_repeat_what_was_sent(self):
        secret = self.SECRET
        profile = {"capacity_g": 450}
        for body in (
            {**TICKET, "profile": {**profile, "allergens": [secret]}},
            {**TICKET, "profile": {**profile, secret: 1}},
            {**TICKET, "profile": {**profile, "stars": {secret: 9}}},
            {**TICKET, "profile": {**profile, "stars": {secret: 5}}},
            {**TICKET, "profile": {**profile, "stars": {secret + " !": 5}}},
            {**TICKET, "profile": {**profile, "avoided_dish_ids": [secret]}},
            {**TICKET, "profile": secret},
            {**TICKET, "style": secret},
            {**TICKET, "restaurant_id": secret},
            {**TICKET, "tier_id": secret},
        ):
            response = self.api.post("advice", json=body)
            self.assertIn(response.status_code, (404, 422))
            self.assertNotIn(secret, response.text)
        for path in (f"restaurants/{secret}", f"{secret}", f"restaurants?limit={secret}"):
            response = self.api.get(path)
            self.assertGreaterEqual(response.status_code, 400)
            self.assertNotIn(secret, response.text)
        self.assertIn("POST /advice 422", self.log())
        self.assertNotIn(secret, self.log())

    def test_calculations_leave_no_trace_of_the_diner(self):
        profile = {
            "capacity_g": 437,
            "allergens": ["lupin"],
            "stars": {"muc": 5},
            "avoided_dish_ids": ["ghe"],
        }
        for path, extra in CALCULATIONS.items():
            self.ok("POST", path, json={**TICKET, "profile": profile, **extra})
        log = self.log()
        for trace in ("437", "lupin", "muc", "ghe"):
            self.assertNotIn(trace, log)
        with closing(sqlite3.connect(self.database)) as connection:
            stored = "\n".join(connection.iterdump())
        self.assertNotIn("lupin", stored)
        self.assertNotIn("437", stored)

    def test_an_unexpected_error_says_nothing(self):
        secret = self.SECRET

        class Broken:
            def summaries(self, limit, offset=0):
                raise RuntimeError(secret)

        self.api.app.state.restaurants = Broken()
        error = self.error("GET", "restaurants", 500, "internal_error")
        self.assertNotIn(secret, str(error))
        self.assertIn("unexpected RuntimeError", self.log())
        self.assertNotIn(secret, self.log())

    def test_a_missing_database_is_a_clear_error(self):
        self.database.unlink()
        self.error("GET", "health", 503, "storage_unavailable")


if __name__ == "__main__":
    unittest.main()
