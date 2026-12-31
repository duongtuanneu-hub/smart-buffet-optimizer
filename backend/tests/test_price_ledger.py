"""The price ledger: what goes in stays as it was, and only what may be used gives a price."""

from __future__ import annotations

import csv
import io
import json
import os
import shutil
import sqlite3
import stat
import tempfile
import threading
import unittest
from contextlib import closing, redirect_stderr, redirect_stdout
from dataclasses import replace
from pathlib import Path
from statistics import fmean
from unittest import mock

from accuracy import price_set
from smart_buffet import ledger_cli
from smart_buffet.modules.menu.repository import SqliteRestaurants
from smart_buffet.modules.price_ledger import ledger_backup, ledger_quality, price_releases
from smart_buffet.modules.price_ledger import models as price_ledger
from smart_buffet.modules.price_ledger.ledger_backup import (
    back_up,
    refuse_repository,
    restore,
    verify,
)
from smart_buffet.modules.price_ledger.ledger_files import (
    OBSERVATION_COLUMNS,
    RIGHTS_COLUMNS,
    read_manifest,
)
from smart_buffet.modules.price_ledger.ledger_ports import Changes, LedgerState
from smart_buffet.modules.price_ledger.ledger_quality import quality_report
from smart_buffet.modules.price_ledger.models import (
    OLDER_RULES,
    DishIngredient,
    Exclusion,
    Ingredient,
    IngredientSpec,
    MenuDish,
    Observation,
    OwnerBasis,
    OwnerStatus,
    ReadMethod,
    ReadStatus,
    ReleaseAction,
    ReleaseRules,
    RightsBasis,
    RightsCheck,
    RightsScope,
    RightsStatus,
    Role,
    RoleBasis,
    Source,
    TermsFinding,
    Verdict,
    broken_rules,
    content_hash,
    role_by_hash,
)
from smart_buffet.modules.price_ledger.price_import import ImportBatch, PriceImporter
from smart_buffet.modules.price_ledger.price_releases import PriceReleases
from smart_buffet.modules.price_ledger.repository import SqlitePriceLedger
from smart_buffet.shared.errors import (
    ConflictError,
    NotFoundError,
    StorageBusyError,
    StorageError,
    ValidationError,
)
from tests import MADE_UP, TRUTH

REPOSITORY = Path(__file__).resolve().parents[2]
DATA = MADE_UP / "docs/accuracy/data"
MANIFEST = DATA / "ledger/manifest.json"
SHOP, OTHER_SHOP = "mau-c-0", "mau-c-1"
TODAY = "2026-12-28"
RULES = ReleaseRules(as_of=TODAY, assumed_owners=True)  # to look at one part at a time
READY = ReleaseRules(as_of=TODAY, min_groups=3, max_age_days=14)  # the policy itself
SUPPORT = ("shop-x", "shop-y")  # with one more shop there are as many owners as the policy asks
SHRIMP = IngredientSpec("S1", "shrimp", "sống, 20-35 con/kg", ("live",), 20, 35, "con_per_kg")


def seen(name: str = "o1", source: str = "shop-a", price: float | None = 500_000, **changes):
    values = {
        "id": name,
        "source_id": source,
        "ingredient_id": "shrimp",
        "spec_id": "S1",
        "role": Role.CALIBRATION,
        "status": ReadStatus.READ,
        "product_name": f"Tôm sú {name}",
        "form": "live",
        "size_low": 24,
        "size_high": 28,
        "size_unit": "con_per_kg",
        "matches_spec": True,
        "species": "tom_su",
        "grade": "",
        "area": "Hà Nội",
        "price_quote": "x",
        "price": price,
        "currency": "VND",
        "quantity": 1,
        "unit": "kg",
        "unit_explicit": True,
        "piece_g_low": None,
        "piece_g_high": None,
        "several_prices_unclear": False,
        "promo": False,
        "in_stock": "yes",
        "price_type": "retail",
        "source_url": f"https://{source}.example/{name}",
        "posted_date": "",
        "observed_date": TODAY,
        "read_method": ReadMethod.DIRECT,
    }
    return Observation(**{**values, **changes})


def check(source: str, finding: TermsFinding = TermsFinding.SILENT, day: str = TODAY):
    return RightsCheck(source, finding, "allows", "", "", "", day)


def batch(*rows: Observation, shops=("shop-a", "shop-b", "shop-c"), **changes) -> ImportBatch:
    values = {
        "name": "test",
        "ingredients": (Ingredient("shrimp", "Tôm"),),
        "specs": (SHRIMP,),
        "sources": tuple(Source(s, s, f"{s}.example") for s in shops),
        "checks": tuple(check(s) for s in shops),
        "observations": rows,
        "legacy_roles": True,
    }
    values = {**values, **changes}
    values["sources"] += tuple(Source(s, s, f"{s}.example") for s in SUPPORT)
    values["checks"] += tuple(check(s) for s in SUPPORT)
    return ImportBatch(**values)


class Desk(PriceReleases):
    """The owner with a consent and a proof of ownership at hand, unless a test says otherwise."""

    def decide_rights(self, sources, status, *rest, **more):
        if status is RightsStatus.APPROVED:
            more.setdefault("basis", RightsBasis.CONSENT)
        return super().decide_rights(sources, status, *rest, **more)

    def join_owner(self, *rest, **more):
        more.setdefault("basis", OwnerBasis.OWNERSHIP_PROOF)
        return super().join_owner(*rest, **more)


class LedgerCase(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.path = self.folder / "ledger.sqlite3"
        self.ledger = SqlitePriceLedger.create(self.path)
        self.importer = PriceImporter(self.ledger, lambda: TODAY)
        self.today = TODAY
        self.releases = Desk(self.ledger, lambda: self.today)

    def support(self, price: float = 500_000, day: str = TODAY, name: str = "") -> None:
        """Two more verified owners with a price that may be used."""
        importer = PriceImporter(self.ledger, lambda: max(day, TODAY))
        rows = [seen(f"{name}{s}", s, price, observed_date=day) for s in SUPPORT]
        self.assertEqual([], importer.run(batch(*rows, shops=()), "test").errors)
        for shop in SUPPORT:
            self.releases.join_owner([shop], f"owner-{shop}", "", "giấy phép", "PO")
        self.approve(*SUPPORT)

    def add(self, *rows: Observation, **changes):
        report = self.importer.run(batch(*rows, **changes), "test")
        self.assertEqual([], report.errors)
        return report

    def approve(self, *shops: str, scope: RightsScope = RightsScope.LOCAL) -> None:
        self.releases.decide_rights(shops, RightsStatus.APPROVED, scope, "đã hỏi", "PO")

    def sql(self, statement: str, *values: object) -> list[tuple]:
        with closing(sqlite3.connect(self.path)) as connection, connection:
            return connection.execute(statement, values).fetchall()

    def price(self, rules: ReleaseRules = RULES) -> float | None:
        return self.releases.compute(rules).prices[0].price_per_kg


class SchemaTests(LedgerCase):
    def test_app_and_ledger_refuse_each_others_files(self) -> None:
        with self.assertRaises(StorageError):
            SqliteRestaurants.open(self.path)
        app = self.folder / "app.sqlite3"
        SqliteRestaurants.open(app)
        with self.assertRaises(StorageError):
            SqlitePriceLedger.open(app)

    def test_only_the_owner_can_read_the_file(self) -> None:
        self.assertEqual(0o600, stat.S_IMODE(self.path.stat().st_mode))

    def test_opening_does_not_create(self) -> None:
        with self.assertRaises(NotFoundError):
            SqlitePriceLedger.open(self.folder / "none.sqlite3")
        self.assertFalse((self.folder / "none.sqlite3").exists())

    def test_every_table_refuses_update_delete_and_replace(self) -> None:
        self.add(seen("o1"), seen("o2"), seen("o3", "shop-b"))
        self.approve("shop-a", "shop-b")
        self.releases.join_owner(["shop-c"], "owner-c", "", "giấy phép", "PO")
        self.importer.correct("o1", seen("o1b"), "gõ sai", "PO")
        self.releases.review("o2", Verdict.MATCH, "", "PO")
        release = self.releases.build(RULES, "PO")
        self.sql_state_rows(release.id)
        tables = [
            name for (name,) in self.sql("SELECT name FROM sqlite_master WHERE type = 'table'")
        ]
        self.assertEqual(20, len(tables))
        for table in tables:
            with self.subTest(table):
                self.assertTrue(self.sql(f"SELECT 1 FROM {table} LIMIT 1"), "no row to try")
                column = self.sql(f"SELECT name FROM pragma_table_info('{table}')")[0][0]
                for statement in (
                    f"UPDATE {table} SET {column} = {column}",
                    f"DELETE FROM {table}",
                    f"INSERT OR REPLACE INTO {table} SELECT * FROM {table}",
                ):
                    with self.assertRaises(sqlite3.IntegrityError):
                        self.sql(statement)
        self.assertEqual([], self.ledger.damage())

    def sql_state_rows(self, release_id: str) -> None:
        """Rows for the tables the use cases of this test do not reach."""
        now = self.sql("SELECT max(id) FROM ledger_events")[0][0]
        digest = self.sql("SELECT content_hash FROM price_releases")[0][0]
        self.sql("INSERT INTO restaurants VALUES ('r', 'R', ?)", now)
        self.sql("INSERT INTO dishes VALUES ('d', 'r', 'D', ?)", now)
        self.sql("INSERT INTO dish_ingredients VALUES ('d', 'shrimp', 'raw', NULL, ?)", now)
        self.sql(
            "INSERT INTO release_decisions VALUES (?, 'revoke', ?, 'x', ?)", release_id, digest, now
        )
        self.sql(
            "INSERT INTO verification_locks VALUES ('l', ?, ?, 'd', '{}', '2026-12-28', ?)",
            release_id,
            digest,
            now,
        )
        self.sql("INSERT INTO verification_openings VALUES ('l', 1, 'x', ?)", now)

    def test_no_table_has_a_hidden_row_number_to_replace_by(self) -> None:
        self.add(seen("o1"))
        for (table,) in self.sql("SELECT name FROM sqlite_master WHERE type = 'table'"):
            with self.subTest(table):
                if table == "ledger_events":  # its number is its identifier, which is guarded
                    self.assertEqual([(1, 1)], self.sql("SELECT rowid, id FROM ledger_events"))
                else:
                    with self.assertRaisesRegex(sqlite3.OperationalError, "no such column: rowid"):
                        self.sql(f"SELECT rowid FROM {table}")

    def test_the_database_refuses_days_that_do_not_exist(self) -> None:
        self.add()
        for changes in ({"observed_date": "2026-02-30"}, {"posted_date": "2026-13-01"}):
            row = seen("o1", **changes)
            with self.assertRaises(ConflictError):
                self.ledger.append("x", "x", "", lambda s, k, row=row: Changes(observations=(row,)))

    def test_an_added_object_is_found_whatever_its_name(self) -> None:
        self.sql(
            "CREATE TRIGGER sqliteXevil BEFORE INSERT ON price_observations"
            " BEGIN SELECT RAISE(IGNORE); END"
        )
        self.assertIn("cấu trúc", self.ledger.damage()[0])

    def test_a_value_nobody_could_have_written_is_a_storage_error(self) -> None:
        self.add(seen("a"))
        release = self.releases.build(RULES, "PO")
        self.sql("DROP TRIGGER price_releases_no_update")
        self.sql("UPDATE price_releases SET rules = '{'")
        self.assertTrue(any(release.id in line for line in self.ledger.damage()))
        for work in (self.ledger.state, lambda: self.ledger.release(release.id)):
            with self.assertRaisesRegex(StorageError, "validate"):
                work()

    def test_a_shop_without_owner_and_an_endless_price_are_damage(self) -> None:
        self.add(seen("a"))
        guards = dict(
            self.sql(
                "SELECT name, sql FROM sqlite_master WHERE name IN"
                " ('source_owners_no_delete', 'price_observations_no_update')"
            )
        )
        for name in guards:
            self.sql(f"DROP TRIGGER {name}")
        endless = seen("a", price=float("inf"))
        self.sql(
            "UPDATE price_observations SET price = 9e999, price_per_kg = 9e999, conversion = ?,"
            " content_hash = ?, duplicate_key = ?",
            endless.conversion,
            content_hash(endless),
            endless.duplicate_key,
        )
        self.sql("DELETE FROM source_owners WHERE source_id = 'shop-b'")
        for definition in guards.values():
            self.sql(definition)
        self.assertEqual(
            ["sources shop-b: không có chủ sở hữu", "price_observations a: nội dung khác lúc ghi"],
            self.ledger.damage(),
        )
        with self.assertRaisesRegex(StorageError, "validate"):
            self.ledger.state()
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(1, ledger_cli.main(["--ledger", str(self.path), "validate"]))
        self.assertIn("FAIL: 2", out.getvalue())

    def test_a_failed_migration_leaves_the_file_as_it_was(self) -> None:
        from smart_buffet.core.migrations import migrate
        from smart_buffet.modules.price_ledger import repository as sqlite_ledger

        steps = sqlite_ledger.load_migrations(sqlite_ledger.MIGRATIONS)
        steps = [*steps, "CREATE TABLE extra (a);\nSELECT nothing FROM nowhere;\n"]
        with (
            closing(sqlite3.connect(self.path, isolation_level=None)) as connection,
            self.assertRaises(sqlite3.Error),
        ):
            migrate(connection, steps, sqlite_ledger.APPLICATION_ID)
        self.assertEqual([(len(steps) - 1,)], self.sql("PRAGMA user_version"))
        self.assertEqual([], self.sql("SELECT 1 FROM sqlite_master WHERE name = 'extra'"))
        self.assertEqual([], SqlitePriceLedger.open(self.path).damage())

    def test_a_release_is_sealed(self) -> None:
        self.add(seen())
        release = self.releases.build(RULES, "PO")
        with self.assertRaisesRegex(sqlite3.IntegrityError, "sealed"):
            self.sql("INSERT INTO release_evidence VALUES (?, 'S1', 'o1', 'shop-a', 1)", release.id)

    def test_rows_cannot_be_slipped_into_an_old_event(self) -> None:
        self.add(seen("o1"))
        self.add(seen("o2"))
        with self.assertRaisesRegex(sqlite3.IntegrityError, "newest event"):
            self.sql("INSERT INTO ingredients VALUES ('late', 'Late', 'x', 1)")

    def test_damage_is_found_when_the_guards_are_taken_away(self) -> None:
        self.add(seen())
        self.sql("DROP TRIGGER price_observations_no_update")
        self.assertEqual(1, len(self.ledger.damage()))
        self.sql("UPDATE price_observations SET price = 1")
        self.assertTrue(any("o1" in line for line in self.ledger.damage()))


class ImportTests(LedgerCase):
    def test_importing_twice_adds_nothing(self) -> None:
        self.add(seen("o1"), seen("o2"))
        again = self.add(seen("o1"), seen("o2"))
        self.assertIsNone(again.event)
        self.assertEqual(({}, 2), (again.added, again.unchanged))
        self.assertEqual(1, len(self.ledger.events()))

    def test_a_dry_run_checks_and_stores_nothing(self) -> None:
        report = self.importer.run(batch(seen()), "test", dry_run=True)
        self.assertEqual((None, 1), (report.event, report.added["observations"]))
        self.assertEqual(0, self.ledger.state().event)

    def test_one_bad_row_stops_the_whole_batch(self) -> None:
        for bad in (
            seen("bad", "nowhere"),
            seen("bad", spec_id="S9"),
            seen("bad", observed_date="2027-01-01"),
            seen("bad", observed_date="2026-02-30"),
            seen("bad", posted_date="2026-02-30"),
            seen("bad", quantity=None),
            seen("bad", form="raw"),
            seen("bad", source_url="file:///etc/passwd"),
            seen("bad", source_url="https://user:pass@shop-a.example/"),
        ):
            with self.subTest(bad):
                report = self.importer.run(batch(seen("good"), bad), "test")
                self.assertTrue(report.errors)
                self.assertEqual(0, self.ledger.state().event)

    def test_what_a_row_refers_to_is_checked_with_a_plain_message(self) -> None:
        dish, link = MenuDish("r/d", "r", "Món"), DishIngredient("r/d", "shrimp", "raw", "S1")
        good = {"restaurants": (("r", "Quán"),), "dishes": (dish,), "dish_ingredients": (link,)}
        for code, changes in {
            "empty": {"restaurants": (("r", ""),)},
            "changed": {"restaurants": (("r", "Quán"), ("r", "Quán khác"))},
            "unknown_restaurant": {"restaurants": ()},
            "unknown_link": {"dishes": ()},
            "unknown_spec": {"dish_ingredients": (replace(link, spec_id="S9"),)},
            "state": {"dish_ingredients": (replace(link, state="nướng"),)},
            "unknown_ingredient": {"specs": (SHRIMP, replace(SHRIMP, id="S2", ingredient_id="x"))},
        }.items():
            with self.subTest(code):
                report = self.importer.run(batch(**{**good, **changes}), "test")
                self.assertEqual(code, report.errors[0].code)
                self.assertEqual(0, self.ledger.state().event)
        # The same line twice is one record.
        self.add(
            **{**good, "dishes": (dish, dish), "ingredients": (Ingredient("shrimp", "Tôm"),) * 2}
        )
        self.assertEqual(1, len(self.ledger.state().dishes))

    def test_a_shop_may_not_take_the_identifier_of_an_owner(self) -> None:
        self.add()
        self.releases.join_owner(["shop-a"], "owner-a", "", "giấy phép", "PO")
        report = self.importer.run(
            batch(shops=("owner-a",), legacy_roles=False, verification_share=0.3), "test"
        )
        self.assertIn("owner_id", {issue.code for issue in report.errors})

    def test_a_crash_while_writing_leaves_nothing(self) -> None:
        def broken(state, known):
            return Changes(ingredients=(Ingredient("a", "A"),), owners=(("nobody", "none"),))

        with self.assertRaises(ConflictError):
            self.ledger.append("import", "test", "", broken)
        self.assertEqual({}, self.ledger.state().ingredients)
        self.assertEqual([], self.ledger.events())

    def test_a_known_identifier_never_changes_its_content(self) -> None:
        self.add(seen("o1", price=500_000))
        report = self.importer.run(batch(seen("o1", price=400_000)), "test")
        self.assertEqual(["changed"], [issue.code for issue in report.errors])
        self.assertEqual(500_000, self.ledger.observation("o1").price)
        # Nor may a specification or a shop start to mean something else.
        other = batch(specs=(replace(SHRIMP, size_high=50),))
        self.assertEqual(["changed"], [i.code for i in self.importer.run(other, "test").errors])

    def test_poor_values_are_stored_and_reported(self) -> None:
        report = self.add(
            seen("none", price=None, status=ReadStatus.PAGE_GONE, read_method=ReadMethod.NOT_READ),
            seen("unit", unit="", quantity=None, unit_explicit=False),
            seen("size", size_low=None, size_high=None, size_unit=""),
            seen("what", spec_id=None, species="UNKNOWN", form="unspecified"),
            seen("dollar", currency="USD"),
        )
        codes = {issue.code for issue in report.issues}
        self.assertLessEqual(
            {"no_price", "no_unit", "size_unknown", "spec_unknown", "species_unknown"}
            | {"form_unknown", "currency"},
            codes,
        )
        self.assertIsNone(self.ledger.observation("none").price)
        self.assertEqual(5, sum(1 for _ in self.ledger.observations()))

    def test_duplicates_are_kept_but_count_once(self) -> None:
        same = {"product_name": "Tôm", "source_url": "https://shop-a.example/x"}
        report = self.add(
            seen("o1", price=100_000, **same), seen("o2", price=100_000, **same), seen("o3")
        )
        self.assertIn("duplicate", {issue.code for issue in report.issues})
        self.approve("shop-a")
        release = self.releases.compute(RULES)
        self.assertEqual(
            (2, 300_000), (release.prices[0].observations, release.prices[0].price_per_kg)
        )

    def test_a_twin_that_may_not_count_does_not_hide_the_one_that_may(self) -> None:
        same = {"product_name": "Tôm", "source_url": "https://shop-a.example/x"}
        self.add(seen("o1", species="", matches_spec=False, **same), seen("o2", **same))
        self.approve("shop-a")
        found = quality_report(self.ledger, RULES)
        self.assertEqual((1, 1), (found.passing, found.passing_if_settled))
        self.assertEqual(1, self.releases.compute(RULES).prices[0].observations)

    def test_conflicts_and_outliers_only_warn(self) -> None:
        rows = [seen(f"o{i}", price=500_000) for i in range(4)] + [seen("far", price=2_000_000)]
        same = [
            seen(f"c{i}", price=p, product_name="Tôm X") for i, p in enumerate((400_000, 600_000))
        ]
        codes = [i.code for i in self.add(*rows, *same).issues]
        self.assertEqual((1, 1), (codes.count("outlier"), codes.count("conflict")))
        self.approve("shop-a")
        self.assertEqual(7, self.releases.compute(RULES).prices[0].observations)

    def test_messages_never_repeat_a_price(self) -> None:
        report = self.add(
            seen("o1", price=123_457), seen("o2", price=9_876_543, product_name="Tôm sú o1")
        )
        self.assertNotRegex(" ".join(i.message for i in report.issues), "123.?457|9.?876.?543")

    def test_concurrent_imports_do_not_lose_rows(self) -> None:
        self.add()
        failures = []

        def work(n: int) -> None:
            try:
                rows = [seen(f"t{n}-{i}", "shop-a") for i in range(20)]
                PriceImporter(SqlitePriceLedger.open(self.path), lambda: TODAY).run(
                    batch(*rows), "t"
                )
            except Exception as error:
                failures.append(error)

        threads = [threading.Thread(target=work, args=(n,)) for n in range(6)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.assertEqual([], failures)
        self.assertEqual(120, sum(1 for _ in self.ledger.observations()))
        self.assertEqual([], self.ledger.damage())

    def test_a_writer_that_waits_too_long_says_so_and_readers_go_on(self) -> None:
        self.add(seen())
        with closing(sqlite3.connect(self.path, isolation_level=None)) as other:
            other.execute("BEGIN IMMEDIATE")
            impatient = SqlitePriceLedger(self.path, busy_timeout_s=0.05)
            with self.assertRaises(StorageBusyError):
                PriceImporter(impatient, lambda: TODAY).run(batch(seen("o2")), "test")
            self.assertEqual("o1", impatient.observation("o1").id)
            # Nor does opening the ledger have to wait.
            again = SqlitePriceLedger.open(self.path, busy_timeout_s=0.05)
            self.assertEqual("o1", again.observation("o1").id)


class CorrectionTests(LedgerCase):
    def test_a_correction_replaces_without_erasing(self) -> None:
        self.add(seen("o1", price=500_000))
        self.approve("shop-a")
        before = self.releases.build(RULES, "PO")
        self.importer.correct("o1", seen("o1b", price=300_000), "gõ sai", "PO")
        self.assertEqual(300_000, self.price())
        self.assertEqual(500_000, self.ledger.observation("o1").price)
        # The old release still says what it said and can still be worked out again.
        self.assertTrue(self.releases.reproduces(before.id))
        self.assertEqual(before, self.ledger.release(before.id))
        with self.assertRaises(ConflictError):
            self.importer.correct("o1", seen("o1c"), "lần nữa", "PO")
        self.importer.correct("o1b", seen("o1c", price=200_000), "lần nữa", "PO")
        self.assertEqual(200_000, self.price())
        self.assertEqual(1, self.releases.compute(RULES).prices[0].observations)

    def test_correcting_one_of_two_identical_rows_corrects_both(self) -> None:
        same = {"product_name": "Tôm", "source_url": "https://shop-a.example/x"}
        self.add(seen("o1", price=900_000, **same), seen("o2", price=900_000, **same))
        self.approve("shop-a")
        self.importer.correct("o1", seen("o1b", price=300_000, **same), "gõ sai", "PO")
        price = self.releases.compute(RULES).prices[0]
        self.assertEqual((300_000, 1), (price.price_per_kg, price.observations))
        # The wrong record does not come back under a new identifier either.
        report = self.importer.run(batch(seen("o3", price=900_000, **same)), "test")
        self.assertEqual(["withdrawn"], [issue.code for issue in report.errors])

    def test_the_right_reading_of_a_price_survives_the_wrong_one(self) -> None:
        same = {"product_name": "Tôm", "source_url": "https://shop-a.example/x"}
        self.add(seen("bad", matches_spec=False, species="khac", **same), seen("good", **same))
        self.approve("shop-a")
        done = self.importer.correct("bad", None, "sai loài", "PO")
        self.assertEqual(((), ("good",), False), (done.copies, done.alike, done.hidden))
        self.assertEqual(500_000, self.price())
        # Only the wrong reading is kept out; the good one can be recorded again and corrected.
        wrong = seen("bad2", matches_spec=False, species="khac", **same)
        report = self.importer.run(batch(wrong), "test")
        self.assertEqual(["withdrawn"], [issue.code for issue in report.errors])
        self.add(seen("good2", **same))
        self.assertEqual(("good2",), self.importer.correct("good", None, "x", "PO").copies)
        self.assertIsNone(self.price())

    def test_a_mismatch_holds_for_every_copy_of_the_record(self) -> None:
        same = {"product_name": "Tôm", "source_url": "https://shop-a.example/x"}
        self.add(seen("o1", **same), seen("o2", **same))
        self.approve("shop-a")
        self.releases.review("o1", Verdict.MISMATCH, "khác giá", "PO")
        self.assertIsNone(self.price())
        report = self.importer.run(batch(seen("o3", **same)), "test")
        self.assertEqual(["withdrawn"], [issue.code for issue in report.errors])
        # Nor does it come back as its own replacement or as that of another row.
        self.add(seen("other"))
        for wrong in ("o1", "other"):
            with self.assertRaisesRegex(ConflictError, "giống hệt"):
                self.importer.correct(wrong, seen("o4", **same), "x", "PO")
        with self.assertRaisesRegex(ConflictError, "giống hệt other"):
            self.importer.correct("other", replace(seen("other"), id="o5"), "x", "PO")
        # Read otherwise it may be right, so it is stored, with a warning.
        near = self.add(seen("o6", read_method=ReadMethod.AI, **same))
        self.assertIn("like_rejected", {issue.code for issue in near.issues})
        self.assertEqual(
            ("o6",), self.releases.review("o1", Verdict.MISMATCH, "vẫn khác", "PO").alike
        )

    def test_a_withdrawn_price_leaves_no_price(self) -> None:
        self.add(seen("o1"))
        self.approve("shop-a")
        self.importer.correct("o1", None, "trang sai", "PO")
        price = self.releases.compute(RULES).prices[0]
        self.assertEqual((None, "không có quan sát đạt"), (price.price_per_kg, price.note))

    def test_a_replacement_comes_from_the_same_shop_and_must_be_valid(self) -> None:
        self.add(seen("o1"), seen("o2", "shop-b"))
        for wrong in (seen("n1", "shop-b"), seen("n1", observed_date="2027-01-01")):
            with self.assertRaises(ValidationError):
                self.importer.correct("o1", wrong, "x", "PO")
        with self.assertRaises(ConflictError):
            self.importer.correct("o1", seen("o2"), "x", "PO")
        with self.assertRaises(ValidationError):
            self.importer.correct("none", None, "x", "PO")


class RightsTests(LedgerCase):
    def test_nothing_is_priced_until_the_owner_approves(self) -> None:
        self.add(seen("a", "shop-a"), checks=(check("shop-a", TermsFinding.PERMITS),))
        self.assertIsNone(self.price())
        self.approve("shop-a")
        self.assertEqual(500_000, self.price())

    def test_each_state_is_told_apart(self) -> None:
        self.add(
            seen("a"),
            checks=(check("shop-a", TermsFinding.FORBIDS), check("shop-b", TermsFinding.NOT_FOUND)),
        )
        state = self.ledger.state()
        self.assertEqual(
            [RightsStatus.RESTRICTED, RightsStatus.UNCLEAR, RightsStatus.UNCHECKED],
            [state.rights_of(s)[0] for s in ("shop-a", "shop-b", "shop-c")],
        )
        with self.assertRaises(ConflictError):  # nobody has read its terms
            self.approve("shop-c")

    def test_a_newer_check_cancels_the_approval(self) -> None:
        old = (check("shop-a", TermsFinding.SILENT, "2026-12-20"),)
        self.add(seen("a"), checks=old)
        self.approve("shop-a")
        self.add(checks=(check("shop-a", TermsFinding.SILENT, "2026-12-27"),))
        self.assertIsNone(self.price())
        # But importing the old file again is not a newer check.
        self.approve("shop-a")
        self.assertIn("old_check", {issue.code for issue in self.add(checks=old).issues})
        self.assertEqual(500_000, self.price())

    def test_another_finding_on_the_same_day_counts(self) -> None:
        self.add(seen("a"))
        self.approve("shop-a")
        self.add(checks=(check("shop-a", TermsFinding.FORBIDS),))
        self.assertEqual(RightsStatus.RESTRICTED, self.ledger.state().rights_of("shop-a")[0])
        report = self.importer.run(
            batch(checks=(check("shop-a"), check("shop-a", TermsFinding.PERMITS))), "test"
        )
        self.assertEqual(["changed"], [issue.code for issue in report.errors])

    def test_a_check_needs_its_day(self) -> None:
        self.add(seen("a"))
        self.approve("shop-a")
        undated = check("shop-a", TermsFinding.FORBIDS, "")
        report = self.importer.run(batch(checks=(undated,)), "test")
        self.assertEqual(["checked_date"], [issue.code for issue in report.errors])
        with self.assertRaises(ConflictError):
            self.ledger.append("x", "x", "", lambda s, k: Changes(checks=(undated,)))

    def test_approving_against_the_terms_must_be_meant(self) -> None:
        self.add(seen("a"), checks=(check("shop-a", TermsFinding.FORBIDS),))
        with self.assertRaisesRegex(ConflictError, "despite-terms"):
            self.approve("shop-a")
        self.releases.decide_rights(
            ["shop-a"],
            RightsStatus.APPROVED,
            RightsScope.LOCAL,
            "thư đồng ý",
            "PO",
            despite_terms=True,
        )
        self.assertEqual(500_000, self.price())

    def test_local_approval_does_not_allow_a_public_release(self) -> None:
        self.add(seen("a"))
        self.approve("shop-a")
        public = replace(RULES, scope=RightsScope.PUBLIC.value)
        self.assertIsNone(self.price(public))
        self.approve("shop-a", scope=RightsScope.PUBLIC)
        self.assertEqual((500_000, 500_000), (self.price(public), self.price()))

    def test_a_simulation_never_includes_a_shop_that_forbids(self) -> None:
        self.add(seen("a"), checks=(check("shop-a", TermsFinding.FORBIDS),))
        with self.assertRaises(ValidationError):
            self.price(replace(RULES, assumed_findings=("forbids",)))
        self.assertIsNone(self.price(replace(RULES, assumed_findings=("silent", "not_found"))))


class RuleTests(unittest.TestCase):
    def test_each_rule(self) -> None:
        cases = {
            Exclusion.UNREAD: {"price": None},
            Exclusion.NOT_RETAIL: {"price_type": "wholesale"},
            Exclusion.UNIT: {"unit_explicit": False},
            Exclusion.CURRENCY: {"currency": "USD"},
            Exclusion.PIECE: {"piece_g_low": 10, "piece_g_high": 20},
            Exclusion.SEVERAL: {"several_prices_unclear": True},
            Exclusion.OTHER_KIND: {"matches_spec": False},
            Exclusion.SPECIES_UNKNOWN: {"species": "UNKNOWN"},
            Exclusion.OTHER_SPECIES: {"species": "khac"},
            Exclusion.GRADE: {"grade": "UNKNOWN"},
            Exclusion.FORM_UNKNOWN: {"form": "unspecified"},
            Exclusion.OTHER_FORM: {"form": "frozen"},
            Exclusion.SIZE_UNKNOWN: {"size_low": None, "size_high": None, "size_unit": ""},
            Exclusion.OTHER_SIZE: {"size_low": 40, "size_high": 50},
            Exclusion.FUTURE: {"observed_date": "2026-12-29"},
            Exclusion.EXPIRED: {"observed_date": "2026-12-20"},
        }
        spec = replace(SHRIMP, species="tom_su", grade="lon")
        rules = ReleaseRules(as_of=TODAY, max_age_days=7)
        self.assertEqual([], broken_rules(seen(grade="lon"), spec, rules))
        for reason, change in cases.items():
            with self.subTest(reason):
                row = seen(**{"grade": "lon", **change})
                self.assertEqual([reason], broken_rules(row, spec, rules))
        self.assertEqual([Exclusion.SPEC_UNKNOWN], broken_rules(seen(), None, rules))

    def test_without_a_limit_no_price_expires(self) -> None:
        self.assertEqual([], broken_rules(seen(observed_date="2020-01-01"), SHRIMP, RULES))

    def test_the_conversion_is_written_out(self) -> None:
        row = seen(price=1_250_000, quantity=500, unit="g")
        self.assertEqual("1250000 VND / 500 g × 1000 = 2500000 VND/kg", row.conversion)
        piece = seen(price=250_000, quantity=0.5, piece_g_low=450, piece_g_high=550)
        self.assertIn("mỗi con 450-550 g", piece.conversion)

    def test_a_role_depends_on_the_name_only(self) -> None:
        roles = [role_by_hash(f"shop-{i}", 0.3) for i in range(2000)]
        self.assertAlmostEqual(0.3, roles.count(Role.VERIFICATION) / 2000, delta=0.04)
        self.assertEqual(role_by_hash("ABC", 0.5), role_by_hash("abc", 0.5))


class ReleaseTests(LedgerCase):
    def test_a_shop_with_many_rows_counts_once(self) -> None:
        self.add(
            *(seen(f"a{i}", "shop-a", 900_000 + i) for i in range(20)),
            seen("b", "shop-b", 400_000),
            seen("c", "shop-c", 500_000),
        )
        self.approve("shop-a", "shop-b", "shop-c")
        price = self.releases.compute(RULES).prices[0]
        self.assertEqual(
            (500_000, 3, 0), (price.price_per_kg, price.groups, price.confirmed_groups)
        )
        # Two shops of one owner are one voice, however different their addresses are.
        self.releases.join_owner(["shop-b", "shop-c"], "owner", "", "giấy phép", "PO")
        self.assertEqual(
            (675_000, 2), (self.price(), self.releases.compute(RULES).prices[0].groups)
        )

    def test_only_confirmed_owners_meet_the_minimum(self) -> None:
        self.add(seen("a"), seen("b", "shop-b"))
        self.approve("shop-a", "shop-b")
        two = ReleaseRules(as_of=TODAY, min_groups=2)
        self.assertIsNone(self.price(two))
        self.releases.join_owner(["shop-a"], "owner-a", "", "x", "PO")
        self.assertIn("1/2", self.releases.compute(two).prices[0].note)
        self.releases.join_owner(["shop-b"], "owner-b", "", "x", "PO")
        self.assertEqual(500_000, self.price(two))

    def test_same_data_and_rules_give_the_same_release(self) -> None:
        self.add(seen("a"), seen("b", "shop-b"))
        self.approve("shop-a", "shop-b")
        first = self.releases.build(RULES, "PO")
        events = len(self.ledger.events())
        self.assertEqual(first, self.releases.build(RULES, "PO"))
        self.assertEqual(events, len(self.ledger.events()))
        # Also in another ledger, filled in another order.
        other = SqlitePriceLedger.create(self.folder / "other.sqlite3")
        importer = PriceImporter(other, lambda: TODAY)
        importer.run(batch(seen("b", "shop-b")), "x")
        importer.run(batch(seen("a")), "x")
        elsewhere = Desk(other, lambda: TODAY)
        for shop in ("shop-b", "shop-a"):
            elsewhere.decide_rights([shop], RightsStatus.APPROVED, RightsScope.LOCAL, "y", "PO")
        self.assertEqual(first.content_hash, elsewhere.compute(RULES).content_hash)

    def test_what_comes_later_does_not_change_an_old_release(self) -> None:
        self.add(seen("a"))
        self.approve("shop-a", "shop-b")
        first = self.releases.build(RULES, "PO")
        self.add(seen("b", "shop-b", 900_000))
        self.releases.decide_rights(
            ["shop-a"], RightsStatus.RESTRICTED, RightsScope.NONE, "x", "PO"
        )
        self.assertTrue(self.releases.reproduces(first.id))
        self.assertEqual(900_000, self.price())

    def test_a_changed_release_no_longer_reproduces(self) -> None:
        self.add(seen("a"))
        self.approve("shop-a")
        release = self.releases.build(RULES, "PO")
        self.sql("DROP TRIGGER release_prices_no_update")
        self.sql("UPDATE release_prices SET price_per_kg = 1")
        self.assertFalse(self.releases.reproduces(release.id))

    def test_publishing_needs_every_threshold_and_the_owner(self) -> None:
        self.add(seen("a"))
        self.one_owner("shop-a")
        undecided = self.releases.build(ReleaseRules(as_of=TODAY), "PO")
        self.assertEqual(2, len(self.releases.blockers(undecided.id)))
        with self.assertRaisesRegex(ConflictError, "BLOCKED"):
            self.releases.decide(undecided.id, ReleaseAction.APPROVE, "x", "PO")
        ready = self.releases.build(READY, "PO")
        self.assertEqual([], self.releases.blockers(ready.id))
        with self.assertRaises(ConflictError):
            self.releases.decide(ready.id, ReleaseAction.PUBLISH, "x", "PO")
        self.assertIsNone(self.releases.active().release_id)

    def publish(self, rules: ReleaseRules = READY) -> str:
        name = self.releases.build(rules, "PO").id
        for action in (ReleaseAction.APPROVE, ReleaseAction.PUBLISH):
            self.releases.decide(name, action, "ổn", "PO")
        return name

    def one_owner(self, *shops: str) -> None:
        self.releases.join_owner(shops, "owner", "", "giấy phép", "PO")
        self.approve(*shops)
        self.support()

    def test_a_release_without_rights_is_out_of_force_at_once(self) -> None:
        self.add(seen("a"))
        self.one_owner("shop-a")
        name = self.publish()
        self.assertEqual(name, self.releases.active().release_id)
        self.add(checks=(check("shop-a", TermsFinding.FORBIDS),))
        found = self.releases.active()
        self.assertEqual((None, name), (found.release_id, found.published))
        self.assertIn("shop-a", found.problems[0])

    def test_a_release_known_to_be_wrong_does_not_come_back(self) -> None:
        self.add(seen("a"))
        self.one_owner("shop-a")
        first = self.publish()
        self.importer.correct("a", seen("a2", price=300_000), "gõ sai", "PO")
        # Without that price only two owners are left behind it (D-81).
        self.assertIsNone(self.releases.active().release_id)
        self.assertTrue(self.releases.active().problems)
        second = self.publish()
        self.assertEqual(
            (second, ()), (self.releases.active().release_id, self.releases.active().problems)
        )
        self.releases.decide(second, ReleaseAction.REVOKE, "x", "PO")
        self.assertEqual(
            (None, first), (self.releases.active().release_id, self.releases.active().published)
        )

    def test_an_expired_release_is_out_of_force_and_does_not_come_back(self) -> None:
        self.add(seen("a"))
        self.one_owner("shop-a")
        first = self.publish()
        self.today = "2027-03-01"
        found = self.releases.active()  # nobody has to revoke it (D-80)
        self.assertEqual((None, first), (found.release_id, found.published))
        self.assertIn("quá thời hạn", found.problems[0])
        PriceImporter(self.ledger, lambda: self.today).run(
            batch(seen("b", observed_date=self.today)), "test"
        )
        self.support(day=self.today, name="new-")
        second = self.publish(replace(READY, as_of=self.today))
        found = self.releases.active()
        self.assertEqual((second, ()), (found.release_id, found.problems))
        self.releases.decide(second, ReleaseAction.REVOKE, "x", "PO")
        found = self.releases.active()
        self.assertEqual((None, first), (found.release_id, found.published))

    def test_owners_joined_later_need_a_new_draft(self) -> None:
        self.add(seen("a"), seen("b", "shop-b"))
        self.approve("shop-a", "shop-b")
        for shop in ("shop-a", "shop-b"):
            self.releases.join_owner([shop], f"owner-{shop}", "", "giấy phép", "PO")
        self.support()
        release = self.releases.build(READY, "PO")
        self.assertEqual([], self.releases.blockers(release.id))
        self.releases.join_owner(["shop-b"], "owner-shop-a", "", "cùng công ty", "PO")
        self.assertIn("shop-b", " ".join(self.releases.blockers(release.id)))
        with self.assertRaisesRegex(ConflictError, "đổi chủ"):
            self.releases.decide(release.id, ReleaseAction.APPROVE, "x", "PO")

    def test_an_early_date_does_not_make_old_prices_fresh(self) -> None:
        self.add(seen("a", observed_date="2026-11-01"))
        self.support(day="2026-11-01")
        self.releases.join_owner(["shop-a"], "owner", "", "giấy phép", "PO")
        self.approve("shop-a")
        release = self.releases.build(replace(READY, as_of="2026-11-02"), "PO")
        self.assertEqual(500_000, release.prices[0].price_per_kg)
        self.assertEqual(1, len(self.releases.blockers(release.id)))
        self.assertIn("quá thời hạn", self.releases.blockers(release.id)[0])
        self.add(seen("a2"))
        self.support(name="new-")
        later = self.releases.build(replace(READY, as_of="2027-01-05"), "PO")
        self.assertEqual(["ngày tính ở tương lai"], self.releases.blockers(later.id))

    def test_the_database_itself_refuses_to_publish_a_simulation(self) -> None:
        self.add(seen("a"))
        release = self.releases.build(replace(READY, assumed_findings=("silent",)), "PO")
        self.assertIn("mô phỏng", self.releases.blockers(release.id)[0])
        event = self.sql("SELECT max(id) FROM ledger_events")[0][0]
        with self.assertRaisesRegex(sqlite3.IntegrityError, "approved draft"):
            self.sql(
                "INSERT INTO release_decisions VALUES (?, 'publish', ?, 'x', ?)",
                release.id,
                release.content_hash,
                event,
            )

    def test_revoking_brings_back_the_one_before(self) -> None:
        self.add(seen("a"))
        self.releases.join_owner(["shop-a", "shop-b"], "owner", "", "giấy phép", "PO")
        self.approve("shop-a", "shop-b")
        self.support()
        names = []
        for row in (None, seen("b", "shop-b", 700_000)):
            if row:
                self.add(row)
            release = self.releases.build(READY, "PO")
            for action in (ReleaseAction.APPROVE, ReleaseAction.PUBLISH):
                self.releases.decide(release.id, action, "ổn", "PO")
            names.append(release.id)
        self.assertEqual(names[1], self.releases.active().release_id)
        self.releases.decide(names[1], ReleaseAction.REVOKE, "sai", "PO")
        self.assertEqual(names[0], self.releases.active().release_id)
        with self.assertRaises(ConflictError):  # the old approval does not bring it back
            self.releases.decide(names[1], ReleaseAction.PUBLISH, "x", "PO")

    def test_later_findings_block_an_older_draft(self) -> None:
        self.add(seen("a"), seen("b"))
        self.one_owner("shop-a")
        release = self.releases.build(READY, "PO")
        self.assertEqual([], self.releases.blockers(release.id))
        self.releases.review("b", Verdict.MISMATCH, "khác giá", "PO")
        self.importer.correct("a", None, "sai", "PO")
        self.releases.decide_rights(
            ["shop-a"], RightsStatus.RESTRICTED, RightsScope.NONE, "x", "PO"
        )
        # The correction, the mismatch, the rights, and too few owners without those rows.
        self.assertEqual(4, len(self.releases.blockers(release.id)))

    def test_trace_shows_every_row_and_why(self) -> None:
        self.add(seen("a"), seen("b", size_low=50, size_high=60), seen("c", "shop-b"))
        self.approve("shop-a")
        trace = self.releases.trace("S1", RULES)
        found = {line.observation.id: line.reasons for line in trace.lines}
        self.assertEqual(
            {"a": (), "b": (Exclusion.OTHER_SIZE.value,), "c": (Exclusion.RIGHTS.value,)}, found
        )
        with self.assertRaises(NotFoundError):
            self.releases.trace("none", RULES)


class PageTests(LedgerCase):
    """The rights of a shop cover its own site only, whatever shop a record names (D-75)."""

    def confirm(self, *shops: str) -> None:
        self.releases.join_owner(shops, "owner", "", "giấy phép", "PO")
        self.approve(*shops)

    def publish(self) -> str:
        self.support()
        name = self.releases.build(READY, "PO").id
        for action in (ReleaseAction.APPROVE, ReleaseAction.PUBLISH):
            self.releases.decide(name, action, "ổn", "PO")
        return name

    def test_a_price_from_a_site_that_forbids_cannot_use_the_rights_of_another_shop(self) -> None:
        for finding in (TermsFinding.FORBIDS, TermsFinding.NOT_FOUND, TermsFinding.SILENT, None):
            with self.subTest(finding):
                self.setUp()
                other = (check("shop-b", finding),) if finding else ()
                row = seen("a", "shop-a", 930_000, source_url="https://shop-b.example/product")
                report = self.add(row, checks=(check("shop-a"), *other))
                self.assertIn("other_host", {issue.code for issue in report.issues})
                self.confirm("shop-a")
                release = self.releases.build(READY, "PO")
                self.assertIsNone(release.prices[0].price_per_kg)
                self.assertEqual((), release.evidence)
                self.assertNotEqual([], self.releases.blockers(release.id))
                with self.assertRaisesRegex(ConflictError, "BLOCKED"):
                    self.releases.decide(release.id, ReleaseAction.APPROVE, "x", "PO")
                self.assertIsNone(self.releases.active().release_id)
                line = self.releases.trace("S1", READY).lines[0]
                self.assertEqual((Exclusion.OTHER_PAGE.value,), line.reasons)
                self.assertEqual((RightsStatus.UNCLEAR, ""), (line.rights, line.rights_evidence))
                found = quality_report(self.ledger, READY)
                self.assertEqual((0, 0), (found.passing, found.passing_if_settled))
                self.assertEqual({Exclusion.OTHER_PAGE.value: 1}, dict(found.reasons))
                simulated = self.releases.compute(replace(READY, assumed_findings=("silent",)))
                self.assertEqual((), simulated.evidence)

    def test_one_host_written_in_different_ways_is_one_site(self) -> None:
        same = {
            "shop-a.example": "https://SHOP-A.Example/1",
            "www.shop-a.example": "http://shop-a.example/1",
            "Shop-A.example.": "https://www.shop-a.example./1",
            " https://www.shop-a.example/ ": "https://shop-a.example:443/1",
            "tôm.example": "https://www.xn--tm-8ja.example/1",
            "ｗｗｗ.shop-a.example": "https://shop-a.example/1",
            "shop-a.example。": "https://ＳＨＯＰ-a。example/1",
        }
        other = {
            "shop-a.example": "https://m.shop-a.example/1",
            "m.shop-a.example": "https://shop-a.example/1",
            "example": "https://shop-a.example/1",
            "shop-a.example ": "https://shop-a.example.shop-b.example/1",
            "": "https://shop-a.example/1",
            "   ": "https://shop-a.example/1",
            "www.": "https://shop-a.example/1",
            "chưa rõ": "https://shop-a.example/1",
            "UNKNOWN": "https://shop-a.example/1",
            "shop%2Da.example": "https://shop-a.example/1",
            "shop-a.example\\x": "https://shop-a.example/1",
            "xn--shop-a-.example": "https://shop-a.example/1",
            "faß.example": "https://fass.example/1",
        }
        for cases, price in ((same, 500_000), (other, None)):
            for host, url in cases.items():
                with self.subTest(host=host, url=url):
                    self.setUp()
                    self.add(
                        seen("a", source_url=url),
                        sources=(Source("shop-a", "shop-a", host),),
                        checks=(check("shop-a"),),
                    )
                    self.confirm("shop-a")
                    self.support()  # so that this shop decides whether there are enough owners
                    self.assertEqual(price, self.price(READY))

    def test_a_shop_without_a_site_is_told_so(self) -> None:
        for host in ("", "www.", "chưa rõ", "UNKNOWN", "shop%2Da.example"):
            with self.subTest(host):
                self.setUp()
                shop = Source("shop-a", "shop-a", host)
                codes = {i.code for i in self.add(seen("a"), sources=(shop,), checks=()).issues}
                self.assertLessEqual({"no_host", "site_unknown"}, codes)
                self.assertEqual(1, quality_report(self.ledger, RULES).issues["site_unknown"])

    def test_an_address_with_a_malformed_host_is_refused(self) -> None:
        for url in ("https://shop%2Da.example/1", "https://shop-a.example\\x/1", "https://a/1"):
            with self.subTest(url):
                report = self.importer.run(batch(seen("a", source_url=url)), "test")
                self.assertEqual(["source_url"], [issue.code for issue in report.errors])

    def test_a_second_site_counts_once_it_is_a_source_with_its_own_rights(self) -> None:
        """The way to confirm that another site belongs to the shop."""
        sources = (Source("shop-a", "A", "shop-a.example"), Source("a-2", "A", "a-shop.example"))
        row = seen("a", "a-2", source_url="https://a-shop.example/1")
        self.add(row, sources=sources, checks=(check("shop-a"), check("a-2")))
        self.releases.join_owner(["shop-a", "a-2"], "owner", "", "giấy phép", "PO")
        self.approve("shop-a")
        self.support()
        self.assertIsNone(self.price(READY))  # one owner, but nobody approved this site
        self.approve("a-2")
        name = self.publish()
        self.assertEqual(name, self.releases.active().release_id)
        self.assertEqual(500_000, self.ledger.release(name).prices[0].price_per_kg)

    def test_a_restricted_site_stays_restricted_under_another_name(self) -> None:
        sources = (
            Source("shop-b", "B", "shop-b.example"),
            Source("b-2", "B2", "www.SHOP-B.example"),
        )
        checks = (check("shop-b", TermsFinding.FORBIDS), check("b-2"))
        self.add(
            seen("b", "b-2", source_url="https://shop-b.example/1"), sources=sources, checks=checks
        )
        self.assertIs(RightsStatus.RESTRICTED, self.ledger.state().rights_of("b-2")[0])
        with self.assertRaisesRegex(ConflictError, "despite-terms"):
            self.approve("b-2")
        simulated = self.releases.compute(replace(RULES, assumed_findings=("silent",)))
        self.assertEqual((), simulated.evidence)
        written = (["b-2"], RightsStatus.APPROVED, RightsScope.LOCAL, "thư đồng ý", "PO")
        self.releases.decide_rights(*written, despite_terms=True)
        self.assertEqual(500_000, self.price())
        # What is learnt about the site later cancels that, whichever name it is recorded under.
        self.releases.decide_rights(
            ["shop-b"], RightsStatus.RESTRICTED, RightsScope.NONE, "thư từ chối", "PO"
        )
        self.assertIsNone(self.price())

    def test_a_published_release_is_out_of_force_when_a_neighbour_is_restricted(self) -> None:
        sources = tuple(Source(n, n, "shop-a.example") for n in ("shop-a", "a-2"))
        self.add(seen("a"), sources=sources, checks=(check("shop-a"), check("a-2")))
        self.confirm("shop-a")
        name = self.publish()
        self.assertEqual(name, self.releases.active().release_id)
        self.add(sources=sources, checks=(check("a-2", TermsFinding.FORBIDS),))
        self.assertIsNone(self.releases.active().release_id)
        self.assertIn("không còn được duyệt", " ".join(self.releases.blockers(name)))

    def test_only_the_owner_brings_back_an_approval_the_site_cancelled(self) -> None:
        for how in ("terms", "owner"):
            with self.subTest(how):
                self.setUp()
                sources = tuple(Source(n, n, "shop-a.example") for n in ("shop-a", "a-2"))
                self.add(seen("a"), sources=sources, checks=(check("shop-a"), check("a-2")))
                self.confirm("shop-a")
                name = self.publish()
                if how == "terms":
                    self.add(sources=sources, checks=(check("a-2", TermsFinding.FORBIDS),))
                else:
                    self.releases.decide_rights(
                        ["a-2"], RightsStatus.RESTRICTED, RightsScope.NONE, "từ chối", "PO"
                    )
                self.assertIs(RightsStatus.RESTRICTED, self.ledger.state().rights_of("shop-a")[0])
                self.add(sources=sources, checks=(check("a-2", TermsFinding.NOT_FOUND),))
                self.assertIs(RightsStatus.UNCLEAR, self.ledger.state().rights_of("shop-a")[0])
                self.assertIsNone(self.releases.active().release_id)
                self.approve("shop-a")
                self.assertEqual(name, self.releases.active().release_id)

    def test_a_consent_holds_for_the_source_it_was_given_for(self) -> None:
        sources = tuple(Source(n, n, "shop-b.example") for n in ("shop-b", "b-2"))
        row = seen("b", "b-2", source_url="https://shop-b.example/1")
        self.add(row, sources=sources, checks=(check("shop-b", TermsFinding.FORBIDS), check("b-2")))
        self.releases.decide_rights(
            ["shop-b"],
            RightsStatus.APPROVED,
            RightsScope.LOCAL,
            "thư đồng ý",
            "PO",
            despite_terms=True,
        )
        rights = self.ledger.state().rights_of
        self.assertEqual(
            [RightsStatus.APPROVED, RightsStatus.RESTRICTED],
            [rights("shop-b")[0], rights("b-2")[0]],
        )
        simulated = self.releases.compute(replace(RULES, assumed_findings=("silent",)))
        self.assertEqual((), simulated.evidence)
        with self.assertRaisesRegex(ConflictError, "despite-terms"):
            self.approve("b-2", scope=RightsScope.PUBLIC)

    def test_a_draft_of_older_rules_says_so(self) -> None:
        self.add(seen("a"))
        self.confirm("shop-a")
        self.support()
        old = self.releases.build(replace(READY, version=OLDER_RULES), "PO")
        self.assertEqual(OLDER_RULES, old.rule_version)
        self.assertEqual(500_000, old.prices[0].price_per_kg)
        self.assertIn("phiên bản quy tắc khác", " ".join(self.releases.blockers(old.id)))
        with self.assertRaisesRegex(ConflictError, "BLOCKED"):
            self.releases.decide(old.id, ReleaseAction.APPROVE, "x", "PO")

    def test_a_correction_cannot_move_a_price_to_another_site(self) -> None:
        self.add(seen("a"))
        self.confirm("shop-a")
        elsewhere = seen("a2", source_url="https://shop-b.example/1")
        with self.assertRaisesRegex(ConflictError, "trang đã khai"):
            self.importer.correct("a", elsewhere, "x", "PO")
        self.assertEqual({}, self.ledger.state().corrections)
        self.assertEqual(500_000, self.price())
        self.importer.correct("a", seen("a3", price=400_000), "gõ sai", "PO")
        self.assertEqual(400_000, self.price())

    def test_a_quarantined_price_can_be_corrected_to_the_right_page(self) -> None:
        self.add(seen("a", source_url="https://news.example/1"))
        self.confirm("shop-a")
        self.assertIsNone(self.price())
        self.importer.correct("a", seen("a2"), "đọc lại ở trang nơi bán", "PO")
        self.assertEqual(500_000, self.price())

    def test_a_release_published_under_older_rules_is_out_of_force(self) -> None:
        self.add(seen("a", source_url="https://shop-b.example/1"))
        self.confirm("shop-a")
        with mock.patch.object(LedgerState, "own_page", lambda state, row: True):
            name = self.publish()
            self.assertEqual(name, self.releases.active().release_id)
        found = self.releases.active()
        self.assertEqual((None, name), (found.release_id, found.published))
        self.assertIn("không đọc từ trang", " ".join(found.problems))


class VerificationTests(LedgerCase):
    """New shops get their role from a hash, before any of their prices is stored."""

    def setUp(self) -> None:
        super().setUp()
        self.add(seen("a"))
        self.settle("shop-a")
        self.support()
        names = [f"new-{i}" for i in range(40)]
        self.judge = next(n for n in names if role_by_hash(n, 0.3) is Role.VERIFICATION)
        self.other = next(n for n in names if role_by_hash(n, 0.3) is Role.CALIBRATION)
        self.new = (self.judge, self.other)
        self.hosts: dict[str, str] = {}  # of shops that are not at <name>.example

    def add_new(self, *rows: Observation):
        changes = {
            "legacy_roles": False,
            "verification_share": 0.3,
            "sources": tuple(Source(n, n, self.hosts.get(n, f"{n}.example")) for n in self.new),
        }
        return self.importer.run(batch(*rows, shops=self.new, **changes), "test")

    def settle(self, *shops: str) -> None:
        """Each its own owner, verified, and approved for use."""
        for shop in shops:
            self.releases.join_owner([shop], f"own-{shop}", "", "giấy phép", "PO")
        self.approve(*shops)

    def lock(self):
        release = self.releases.build(READY, "PO")
        return self.releases.lock(release.id, '{"WAPE": "< 10%"}', "PO")

    def test_the_role_must_come_before_the_prices(self) -> None:
        report = self.add_new(seen("v", self.judge))
        self.assertEqual(["role_first"], [issue.code for issue in report.errors])
        self.assertEqual([], self.add_new().errors)
        self.assertEqual([], self.add_new(seen("v", self.judge)).errors)
        self.assertIs(Role.VERIFICATION, self.ledger.observation("v").role)

    def test_the_database_refuses_the_other_role(self) -> None:
        self.add_new()
        wrong = seen("v", self.judge, role=Role.CALIBRATION)
        with self.assertRaisesRegex(ConflictError, "role"):
            self.ledger.append("x", "x", "", lambda s, k: Changes(observations=(wrong,)))

    def test_verification_rows_give_no_price_and_stay_hidden(self) -> None:
        self.add_new()
        self.add_new(seen("v", self.judge, 900_000))
        self.approve(self.judge)
        self.assertEqual(500_000, self.price())
        lines = {line.observation.id: line for line in self.releases.trace("S1", RULES).lines}
        self.assertFalse(lines["v"].price_visible)
        self.assertTrue(lines["a"].price_visible)
        self.assertNotIn("v", {row.id for row in self.releases.sample(10, 1)})

    def test_a_set_is_opened_once_and_only_for_rows_after_the_lock(self) -> None:
        self.add_new()
        self.add_new(seen("early", self.judge))
        lock = self.lock()
        with self.assertRaisesRegex(ConflictError, "chưa có quan sát"):
            self.releases.open_verification(lock.id, "đánh giá", "PO")
        self.add_new(seen("late", self.judge))
        with self.assertRaisesRegex(ConflictError, "nguồn đã được duyệt"):  # D-75
            self.releases.open_verification(lock.id, "đánh giá", "PO")
        self.approve(self.judge)
        with self.assertRaisesRegex(ConflictError, "đã xác minh chủ"):  # D-81
            self.releases.open_verification(lock.id, "đánh giá", "PO")
        self.settle(self.judge)
        shown = self.releases.open_verification(lock.id, "đánh giá", "PO")
        self.assertEqual(["late"], [row.id for row in shown])
        self.assertEqual("open_verification", self.ledger.events()[-1].kind)
        with self.assertRaisesRegex(ConflictError, "một lần"):
            self.releases.open_verification(lock.id, "lần nữa", "PO")
        lines = {line.observation.id: line for line in self.releases.trace("S1", RULES).lines}
        self.assertTrue(lines["late"].price_visible)
        self.assertFalse(lines["early"].price_visible)

    def test_a_price_seen_by_one_opening_is_not_new_for_another(self) -> None:
        self.add_new()
        first = self.lock()
        second = self.releases.lock(first.release_id, '{"MAE": "< 5%"}', "PO")
        self.add_new(seen("v", self.judge))
        self.settle(self.judge)
        self.releases.open_verification(first.id, "x", "PO")
        with self.assertRaises(ConflictError):
            self.releases.open_verification(second.id, "x", "PO")

    def test_prices_seen_before_the_ledger_can_never_verify(self) -> None:
        lock = self.lock()
        rows = seen("old", "shop-b", role=Role.VERIFICATION)
        other = SqlitePriceLedger.create(self.folder / "legacy.sqlite3")
        known = (seen("a"), seen("c", "shop-c"), seen("x", "shop-x"))
        PriceImporter(other, lambda: TODAY).run(batch(*known, rows), "x")
        self.assertIs(RoleBasis.LEGACY, other.state().owner_of("shop-b").role_basis)
        releases = Desk(other, lambda: TODAY)
        for shop in ("shop-a", "shop-b", "shop-c", "shop-x"):
            releases.join_owner([shop], f"own-{shop}", "", "giấy phép", "PO")
            releases.decide_rights([shop], RightsStatus.APPROVED, RightsScope.LOCAL, "x", "PO")
        release = releases.build(READY, "PO")
        old_lock = releases.lock(release.id, '{"WAPE": 1}', "PO")
        later = replace(rows, id="later", product_name="x")
        refused = PriceImporter(other, lambda: TODAY).run(batch(later), "x")
        self.assertEqual(["closed_set"], [issue.code for issue in refused.errors])
        with self.assertRaises(ConflictError):
            releases.open_verification(old_lock.id, "x", "PO")
        self.assertTrue(lock.id)

    def test_a_shop_cannot_be_called_legacy_later(self) -> None:
        with self.assertRaisesRegex(ConflictError, "first import"):
            self.importer.run(batch(shops=("late-shop",)), "test")

    def test_an_owner_on_both_sides_is_found_and_its_rows_stop_counting(self) -> None:
        self.add_new()
        self.add_new(seen("v", self.judge), seen("c", self.other, 700_000))
        self.approve(self.judge, self.other)
        lock = self.lock()
        group = self.releases.join_owner(self.new, "one-owner", "", "cùng công ty", "PO")
        self.assertEqual((Role.CALIBRATION, OwnerStatus.CONFIRMED), (group.role, group.status))
        trace = self.releases.trace("S1", RULES)
        reasons = next(line.reasons for line in trace.lines if line.observation.id == "v")
        self.assertIn(Exclusion.LEAKED.value, reasons)
        report = quality_report(self.ledger, RULES)
        self.assertEqual(([], 1), (report.leaks, len(report.past_leaks)))
        with self.assertRaisesRegex(ConflictError, "chưa có quan sát"):
            self.releases.open_verification(lock.id, "x", "PO")
        # The same file can still be imported again.
        self.assertEqual([], self.add_new(seen("v", self.judge)).errors)
        # Its hidden price may be withdrawn, but not turned into a calibration price.
        with self.assertRaisesRegex(ConflictError, "đổi vai trò"):
            self.importer.correct("v", seen("v2", self.judge), "x", "PO")
        self.importer.correct("v", None, "x", "PO")
        # A settled leak does not stop releases for ever.
        ready = self.releases.build(READY, "PO")
        self.assertEqual([], self.releases.blockers(ready.id))

    def test_a_confirmed_owner_split_over_both_sets_is_a_leak(self) -> None:
        judges = [
            n for n in map("j-{}".format, range(40)) if role_by_hash(n, 0.3) is Role.VERIFICATION
        ]
        for settle in ("join", "withdraw"):
            with self.subTest(settle):
                self.setUp()
                self.new = (*judges[:2], self.other)
                self.add_new()
                self.add_new(*(seen(f"p-{n}", n) for n in self.new))
                self.releases.join_owner(judges[:2], "one", "", "cùng công ty", "PO")
                self.assertEqual([], quality_report(self.ledger, RULES).leaks)
                self.releases.join_owner([judges[0], self.other], "two", "", "cùng chủ", "PO")
                self.assertIn(judges[1], quality_report(self.ledger, RULES).leaks[0])
                if settle == "join":
                    self.releases.join_owner([judges[1]], "two", "", "cùng công ty", "PO")
                else:  # the first join was a mistake: the way out costs the prices of that shop
                    self.importer.correct(f"p-{judges[1]}", None, "gộp nhầm chủ", "PO")
                self.assertEqual([], quality_report(self.ledger, RULES).leaks)

    def test_a_correction_passes_the_same_checks_as_an_import(self) -> None:
        self.add_new()
        same = {"product_name": "Tôm", "source_url": "https://x.example/1"}
        hidden = seen("v", self.judge, 900_000, observed_date="2026-12-20", **same)
        self.add_new(hidden, seen("c", self.other))
        self.releases.join_owner(self.new, "one-owner", "", "cùng công ty", "PO")
        self.add_new(seen("fresh", self.judge))
        said = set()
        for price in (900_000.0, 5.0):
            with self.assertRaisesRegex(ConflictError, "sau ngày 2026-12-20") as refused:
                self.importer.correct("fresh", replace(hidden, id="r", price=price), "x", "PO")
            said.add(str(refused.exception))
        self.assertEqual(1, len(said))
        self.assertEqual({}, self.ledger.state().corrections)

    def test_an_old_verification_price_cannot_come_back_as_calibration(self) -> None:
        self.add_new()
        self.add_new(seen("v", self.judge, 900_000), seen("c", self.other))
        self.releases.join_owner(self.new, "one-owner", "", "cùng công ty", "PO")
        said = set()
        for price in (900_000, 5):  # the answer is the same whether the guess is right or not
            report = self.add_new(replace(seen("v", self.judge, price), id="again"))
            said.add(tuple((i.code, i.message) for i in report.issues))
        self.assertEqual(1, len(said))
        self.assertEqual("moved_role", next(iter(said))[0][0])
        tomorrow = "2026-12-29"
        importer = PriceImporter(self.ledger, lambda: tomorrow)
        later = batch(
            seen("new", self.judge, observed_date=tomorrow), shops=self.new, legacy_roles=False
        )
        self.assertEqual([], importer.run(later, "test").errors)

    def test_withdrawing_a_hidden_price_says_nothing_about_its_copies(self) -> None:
        self.add_new()
        same = {"product_name": "Tôm", "source_url": "https://x.example/1"}
        self.add_new(seen("v1", self.judge, **same), seen("v2", self.judge, **same))
        self.add_new(seen("v3", self.judge, **same))
        done = self.importer.correct("v1", None, "x", "PO")
        self.assertEqual(((), (), True), (done.copies, done.alike, done.hidden))
        self.assertEqual({"v1"}, set(self.ledger.state().corrections))

    def test_hidden_prices_cannot_be_guessed_by_importing(self) -> None:
        self.add_new()
        row = seen("v", self.judge, 900_000)
        self.add_new(row)
        said = [
            [(i.code, i.message) for i in self.add_new(guess).issues]
            for guess in (row, replace(row, price=1.0))
        ]
        self.assertEqual(said[0], said[1])
        self.assertEqual(["kept_hidden"], [code for code, _ in said[0]])
        self.assertEqual(900_000, self.ledger.observation("v").price)
        for price in (900_000, 5):
            report = self.add_new(replace(row, id=f"copy-{price}", price=float(price)))
            self.assertNotIn("duplicate", {i.code for i in report.issues})
        self.assertNotIn("duplicate", quality_report(self.ledger, RULES).issues)

    def test_only_rows_seen_since_the_lock_and_still_valid_are_opened(self) -> None:
        self.add_new()
        lock = self.lock()
        with self.assertRaisesRegex(ConflictError, "mô phỏng"):
            simulated = self.releases.build(replace(RULES, assumed_findings=("silent",)), "PO")
            self.releases.lock(simulated.id, '{"WAPE": 1}', "PO")
        self.add_new(
            seen("before", self.judge, observed_date="2026-12-27"),
            seen("wrong", self.judge),
            seen("good", self.judge),
            seen("elsewhere", self.judge, source_url="https://news.example/1"),
            seen("promo", self.judge, promo=True),  # D-80
        )
        self.importer.correct("wrong", None, "x", "PO")
        self.settle(self.judge)
        shown = self.releases.open_verification(lock.id, "x", "PO")
        self.assertEqual(["good"], [row.id for row in shown])
        lines = {line.observation.id: line for line in self.releases.trace("S1", RULES).lines}
        hidden = ("before", "wrong", "elsewhere", "promo")
        self.assertEqual(
            {"good": True, **dict.fromkeys(hidden, False)},
            {n: lines[n].price_visible for n in ("good", *hidden)},
        )

    def test_a_page_shared_by_both_sets_is_a_leak_until_it_is_settled(self) -> None:
        """Also when the shops say nothing about their own address."""
        sources = tuple(Source(n, n, "") for n in self.new)
        settings = {"shops": (), "legacy_roles": False, "verification_share": 0.3}
        self.importer.run(batch(sources=sources, **settings), "test")
        rows = [seen(f"n-{n}", n, source_url="https://www.news.example/1") for n in self.new]
        self.assertEqual([], self.importer.run(batch(*rows, **settings), "test").errors)
        release = self.releases.build(READY, "PO")
        self.assertIn("news.example", quality_report(self.ledger, RULES).leaks[0])
        self.assertIn("cả hai tập", " ".join(self.releases.blockers(release.id)))
        self.importer.correct(f"n-{self.other}", None, "không rõ nơi bán", "PO")
        self.assertEqual([], quality_report(self.ledger, RULES).leaks)

    def test_a_calibration_shop_cannot_join_a_verification_owner(self) -> None:
        self.add_new()
        self.releases.join_owner([self.judge], "judges", "", "x", "PO")
        with self.assertRaises(ConflictError):
            self.releases.join_owner(["shop-a"], "judges", "", "x", "PO")

    def test_one_page_in_both_sets_is_a_leak(self) -> None:
        sources = tuple(Source(n, n, "www.same.example") for n in self.new)
        settings = {"shops": (), "legacy_roles": False, "verification_share": 0.3}
        report = self.importer.run(batch(sources=sources, **settings), "test")
        self.assertIn("shared_host", {issue.code for issue in report.issues})
        # The first price on the second side makes it a leak, and withdrawing it settles a
        # mistyped address.
        self.importer.run(batch(seen("v", self.judge), **settings), "test")
        self.assertEqual([], quality_report(self.ledger, RULES).leaks)
        self.importer.run(batch(seen("c", self.other), **settings), "test")
        self.assertIn("same.example", quality_report(self.ledger, RULES).leaks[0])
        self.importer.correct("c", None, "ghi nhầm trang", "PO")
        self.assertEqual([], quality_report(self.ledger, RULES).leaks)

    def test_a_shop_without_prices_still_links_two_others(self) -> None:
        judges = [
            n for n in map("j-{}".format, range(40)) if role_by_hash(n, 0.3) is Role.VERIFICATION
        ]
        empty, judge = judges[:2]
        self.new = (empty, judge, self.other)
        self.add_new()
        lock = self.lock()
        self.releases.join_owner([empty, judge], "one", "", "cùng công ty", "PO")
        self.releases.join_owner([empty, self.other], "two", "", "cùng công ty", "PO")
        self.add_new(seen("v", judge), seen("c", self.other))
        found = quality_report(self.ledger, RULES).leaks
        self.assertEqual(1, len(found))
        for part in ("chủ one", "chủ two", judge, self.other):
            self.assertIn(part, found[0])
        release = self.releases.build(READY, "PO")
        self.assertIn("cả hai tập", " ".join(self.releases.blockers(release.id)))
        with self.assertRaisesRegex(ConflictError, "cả hai tập"):
            self.releases.open_verification(lock.id, "x", "PO")

    def test_withdrawing_after_the_lock_does_not_free_the_set(self) -> None:
        for link in ("owner", "page"):
            with self.subTest(link):
                self.setUp()
                judges = [
                    n
                    for n in map("j-{}".format, range(40))
                    if role_by_hash(n, 0.3) is Role.VERIFICATION
                ]
                empty, judge = judges[:2]
                self.new = (empty, judge, self.other)
                page = {"source_url": "https://shared.example/1"} if link == "page" else {}
                if page:
                    self.hosts = {judge: "shared.example", self.other: "www.shared.example"}
                self.add_new()
                if page:  # one site is one owner; what follows holds even if that was missed
                    with self.assertRaisesRegex(ConflictError, "trang web"):
                        self.settle(self.other, judge)
                with mock.patch.object(price_releases, "_same_owner", return_value=[]):
                    self.settle(self.other, judge)
                self.add_new(seen("c", self.other, **page))
                lock = self.lock()  # built from the price of `other`
                if link == "owner":
                    self.releases.join_owner([empty, judge], "one", "", "cùng công ty", "PO")
                    self.releases.join_owner([empty, self.other], "two", "", "cùng chủ", "PO")
                self.add_new(seen("v", judge, **page))
                self.importer.correct("c", None, "rút để mở", "PO")
                self.assertEqual([], quality_report(self.ledger, RULES).leaks)
                with self.assertRaisesRegex(ConflictError, "có liên hệ") as refused:
                    self.releases.open_verification(lock.id, "x", "PO")
                self.assertIn(judge, str(refused.exception))
                self.assertEqual((), self.ledger.state().openings)
                # A release built without that shop can be verified, with prices read after it.
                again = self.lock()
                self.add_new(seen("v2", judge, **page))
                shown = self.releases.open_verification(again.id, "x", "PO")
                self.assertEqual(["v2"], [row.id for row in shown])

    def test_a_page_once_used_by_a_shop_of_the_release_still_links_the_set(self) -> None:
        """Also when no declared site says so, and the price from that page was withdrawn."""
        self.add_new()
        self.settle(*self.new)
        strange = seen("c2", self.other, source_url=f"https://{self.judge}.example/9")
        self.add_new(seen("c", self.other), strange)
        self.importer.correct("c2", None, "không phải trang của nơi bán", "PO")
        lock = self.lock()
        self.add_new(seen("v", self.judge))
        self.assertEqual([], quality_report(self.ledger, RULES).leaks)
        with self.assertRaisesRegex(ConflictError, "có liên hệ"):
            self.releases.open_verification(lock.id, "x", "PO")

    def test_an_old_verification_price_cannot_come_back_under_another_shop(self) -> None:
        self.add_new()
        page = {"source_url": "https://www.moved.example/1"}
        self.add_new(seen("v", self.judge, 900_000, **page))
        self.importer.correct("v", None, "ghi nhầm nơi bán", "PO")
        for url in (page["source_url"], "https://moved.example./2"):  # one host, written otherwise
            report = self.add_new(seen("c", self.other, 900_000, source_url=url))
            self.assertEqual(["moved_role"], [issue.code for issue in report.errors])
        self.assertEqual([], self.add_new(seen("d", self.other)).errors)  # from another page

    def test_a_lock_needs_measures(self) -> None:
        release = self.releases.build(READY, "PO")
        for metrics in ("", "{}", "[1]", "WAPE", '{"a": "\\ud800"}'):
            with self.assertRaises(ValidationError):
                self.releases.lock(release.id, metrics, "PO")


class BackupTests(LedgerCase):
    def setUp(self) -> None:
        super().setUp()
        self.add(seen("a"), seen("b"))
        self.copies = self.folder / "copies"

    def test_a_round_trip_brings_everything_back(self) -> None:
        made = back_up(self.path, self.copies)
        self.assertEqual((2, ()), (made.observations, verify(made.path).problems))
        self.assertEqual(0o600, stat.S_IMODE(made.path.stat().st_mode))
        before = self.releases.compute(RULES)
        self.add(seen("later"))
        with self.assertRaises(ConflictError):
            restore(made.path, self.path, replace=False, safety_folder=self.copies)
        self.assertEqual(3, sum(1 for _ in self.ledger.observations()))
        kept = restore(made.path, self.path, replace=True, safety_folder=self.copies)
        self.assertEqual(3, verify(kept).observations)
        self.assertEqual(before, self.releases.compute(RULES))
        self.assertEqual([], self.ledger.damage())
        # The restored ledger is a working one, and restoring left the copy alone.
        self.add(seen("again"))
        self.assertEqual((), verify(made.path).problems)

    def test_restoring_where_nothing_is(self) -> None:
        made = back_up(self.path, self.copies)
        target = self.folder / "new" / "ledger.sqlite3"
        self.assertIsNone(restore(made.path, target, replace=False, safety_folder=self.copies))
        self.assertEqual(2, sum(1 for _ in SqlitePriceLedger.open(target).observations()))

    def test_a_damaged_copy_is_refused_and_the_ledger_stays(self) -> None:
        made = back_up(self.path, self.copies)
        good = made.path.read_bytes()
        for bad in (
            good[: len(good) // 2],
            b"",
            b"not a database",
            good.replace(b"shop-a", b"shop-x"),
        ):
            made.path.write_bytes(bad)
            with self.subTest(len(bad)):
                self.assertTrue(verify(made.path).problems)
                with self.assertRaises(StorageError):
                    restore(made.path, self.path, replace=True, safety_folder=self.copies)
        self.assertEqual(2, sum(1 for _ in self.ledger.observations()))

    def test_a_copy_without_its_sum_or_from_the_app_is_refused(self) -> None:
        made = back_up(self.path, self.copies)
        made.path.with_name(made.path.name + ".sha256").unlink()
        self.assertTrue(verify(made.path).problems)
        app = self.folder / "app.sqlite3"
        SqliteRestaurants.open(app)
        self.assertTrue(any("không phải sổ giá" in p for p in verify(app).problems))

    def test_a_ledger_that_is_already_damaged_is_not_copied(self) -> None:
        self.sql("DROP TRIGGER price_observations_no_update")
        self.sql("UPDATE price_observations SET price = 1")
        with self.assertRaises(StorageError):
            back_up(self.path, self.copies)
        self.assertEqual([], list(self.copies.iterdir()))

    def test_a_damaged_ledger_is_moved_aside_and_replaced(self) -> None:
        made = back_up(self.path, self.copies)
        good = self.path.read_bytes()

        def changed() -> None:
            self.sql("DROP TRIGGER price_observations_no_update")
            self.sql("UPDATE price_observations SET price = 1")

        def table_gone() -> None:
            self.sql("DROP TRIGGER observation_reviews_no_update")
            self.sql("DROP TABLE observation_reviews")

        for name, harm in {
            "changed": changed,
            "table gone": table_gone,
            "cut short": lambda: self.path.write_bytes(good[: len(good) // 2]),
            "not a database": lambda: self.path.write_bytes(b"x" * 5000),
        }.items():
            with self.subTest(name):
                harm()
                broken = self.path.read_bytes()
                kept = restore(made.path, self.path, replace=True, safety_folder=self.copies)
                self.assertIn(".damaged-", kept.name)
                self.assertEqual(broken, kept.read_bytes())
                self.assertEqual([], self.ledger.damage())
                self.assertEqual(2, sum(1 for _ in self.ledger.observations()))

    def test_a_file_of_another_program_is_not_replaced(self) -> None:
        made = back_up(self.path, self.copies)
        app = self.folder / "app.sqlite3"
        SqliteRestaurants.open(app)
        before = app.read_bytes()
        with self.assertRaisesRegex(ConflictError, "không phải sổ giá"):
            restore(made.path, app, replace=True, safety_folder=self.copies)
        self.assertEqual(before, app.read_bytes())
        notes = self.folder / "notes.txt"
        notes.write_text("ghi chú")
        with self.assertRaisesRegex(ConflictError, "không phải sổ giá"):
            restore(made.path, notes, replace=True, safety_folder=self.copies)
        self.assertEqual("ghi chú", notes.read_text())
        self.sql("PRAGMA user_version = 99")
        with self.assertRaisesRegex(ConflictError, "mới hơn"):
            restore(made.path, self.path, replace=True, safety_folder=self.copies)
        self.assertEqual([(99,)], self.sql("PRAGMA user_version"))

    def test_a_failure_after_the_move_says_where_the_old_ledger_is(self) -> None:
        made = back_up(self.path, self.copies)
        self.path.write_bytes(b"x" * 5000)
        self.path.chmod(0o644)
        failing = mock.patch.object(
            ledger_backup, "_replace_contents", side_effect=StorageError("đĩa đầy")
        )
        with failing, self.assertRaisesRegex(StorageError, r"đĩa đầy.*\.damaged-"):
            restore(made.path, self.path, replace=True, safety_folder=self.copies)
        kept = next(self.folder.glob("*.damaged-*"))
        self.assertEqual(0o600, stat.S_IMODE(kept.stat().st_mode))

    def test_nothing_written_around_a_restore_is_lost(self) -> None:
        """Each row that was confirmed is in the safety copy or in the restored ledger."""
        made = back_up(self.path, self.copies)
        written, failures, stop = [], [], threading.Event()

        def write() -> None:
            n = 0
            while not stop.is_set():
                try:
                    self.add(seen(f"w{n}"))
                    written.append(f"w{n}")
                except Exception as error:
                    failures.append(error)
                n += 1

        writer = threading.Thread(target=write)
        writer.start()
        try:
            copies = []
            for _ in range(5):
                copies.append(
                    restore(made.path, self.path, replace=True, safety_folder=self.copies)
                )
        finally:
            stop.set()
            writer.join()
        self.assertEqual([], failures)
        found = {
            row.id
            for path in (*copies, self.path)
            for row in SqlitePriceLedger.open(path).observations()
        }
        self.assertEqual(set(), set(written) - found)
        self.assertEqual([], self.ledger.damage())

    def test_a_sum_file_that_is_no_text_is_a_problem_not_a_crash(self) -> None:
        made = back_up(self.path, self.copies)
        made.path.with_name(made.path.name + ".sha256").write_bytes(b"\xff\xfe\x00")
        self.assertTrue(verify(made.path).problems)

    def test_no_ledger_or_copy_inside_a_repository(self) -> None:
        (self.folder / "repo/.git").mkdir(parents=True)
        with self.assertRaises(ConflictError):
            refuse_repository(self.folder / "repo/deep/ledger.sqlite3")
        with self.assertRaises(ConflictError):
            back_up(self.path, self.folder / "repo")

    def test_nor_inside_a_bare_repository(self) -> None:
        bare = self.folder / "bare"
        for name in ("objects", "refs"):
            refuse_repository(bare / "x")  # not yet one
            (bare / name).mkdir(parents=True)
        (bare / "HEAD").write_text("ref: refs/heads/main\n", "utf-8")
        for path in (bare / "x", bare / "deep/x"):
            with self.assertRaises(ConflictError):
                refuse_repository(path)
        (bare / "HEAD").unlink()  # an old layout: a link to a branch without a commit
        (bare / "HEAD").symlink_to("refs/heads/main")
        with self.assertRaises(ConflictError):
            refuse_repository(bare / "x")

    def test_copying_while_others_write(self) -> None:
        stop, failures = threading.Event(), []

        def write() -> None:
            n = 0
            while not stop.is_set() and n < 200:
                try:
                    self.add(seen(f"w{n}"))
                except Exception as error:
                    failures.append(error)
                n += 1

        writer = threading.Thread(target=write)
        writer.start()
        try:
            checks = [verify(back_up(self.path, self.copies).path) for _ in range(5)]
        finally:
            stop.set()
            writer.join()
        self.assertEqual([], failures)
        self.assertEqual([()] * 5, [found.problems for found in checks])


class PriceSetFilesTests(LedgerCase):
    """Files like those of price set V2, through the general rules of the ledger. The prices are
    made up, so the right answer is known. The original 294 rows: `accuracy.private_data`."""

    def setUp(self) -> None:
        super().setUp()
        self.report = self.importer.run(read_manifest(MANIFEST), "test")

    def test_all_of_it_goes_in(self) -> None:
        self.assertEqual([], self.report.errors)
        self.assertEqual(TRUTH.observations, self.report.added["observations"])
        self.assertEqual([], self.ledger.damage())
        self.assertIsNone(self.importer.run(read_manifest(MANIFEST), "test").event)

    def test_no_shop_is_approved_yet_so_nothing_has_a_price(self) -> None:
        found = quality_report(self.ledger, RULES)
        self.assertEqual((0, 0), (found.passing, found.specs_priced))
        self.assertNotIn("approved", found.rights)

    def test_prices_read_in_a_newspaper_are_not_those_of_the_shop(self) -> None:
        """One names a shop but was read elsewhere; the shop of the others has no site."""
        state = self.ledger.state()
        rows = {row.id: row for row in self.ledger.observations() if not state.own_page(row)}
        self.assertEqual(3, len(rows))
        self.assertEqual(TRUTH.elsewhere, set(rows))
        self.assertEqual({"bao-mau.example.vn"}, {row.page_host for row in rows.values()})
        self.assertEqual(
            {"", "mau-c-bao.example.vn"}, {state.sites[r.source_id] for r in rows.values()}
        )
        shops = sorted({row.source_id for row in rows.values()})
        self.releases.decide_rights(
            shops, RightsStatus.APPROVED, RightsScope.LOCAL, "thử", "PO", despite_terms=True
        )
        lines = {
            line.observation.id: line
            for spec in {row.spec_id for row in rows.values()}
            for line in self.releases.trace(spec, RULES).lines
        }
        for name in rows:
            self.assertFalse(lines[name].counted)
            self.assertIn(Exclusion.OTHER_PAGE.value, lines[name].reasons)

    def test_the_same_rows_and_prices_as_price_set_v2(self) -> None:
        rules = replace(RULES, assumed_findings=("not_found", "silent"), with_promo=True)
        release = self.releases.compute(rules)
        with (price_set.FOLDER / price_set.REFERENCE).open(encoding="utf-8", newline="") as file:
            expected = {row["ingredient_id"]: row for row in csv.DictReader(file)}
        proof = {
            spec: {e.observation_id for e in release.evidence if e.spec_id == spec}
            for spec in expected
        }
        self.assertEqual(set(expected), {p.spec_id for p in release.prices})
        for price in release.prices:
            row = expected[price.spec_id]
            with self.subTest(price.spec_id):
                self.assertEqual(row["price_per_kg"], str(price.price_per_kg or ""))
                self.assertEqual(
                    (row["low"], row["high"]), (str(price.low or ""), str(price.high or ""))
                )
                self.assertEqual(int(row["sellers"]), price.groups)
                self.assertEqual(TRUTH.v2.get(price.spec_id), price.price_per_kg)
                self.assertEqual(TRUTH.sellers[price.spec_id], price.groups)
                self.assertEqual(
                    set(filter(None, row["observation_ids"].split("|"))), proof[price.spec_id]
                )

    def test_forgetting_any_rule_about_the_record_changes_a_price(self) -> None:
        """So these files are as strict a test of the rules as the original ones. Neither can hold
        a row of the wrong grade: `price_set` refuses such a file."""
        rules = replace(RULES, assumed_findings=("not_found", "silent"), with_promo=True)
        right = {p.spec_id: p.price_per_kg for p in self.releases.compute(rules).prices}
        for forgotten in (
            Exclusion.UNREAD,
            Exclusion.NOT_RETAIL,
            Exclusion.UNIT,
            Exclusion.PIECE,
            Exclusion.SEVERAL,
            Exclusion.OTHER_KIND,
            Exclusion.SPECIES_UNKNOWN,
            Exclusion.OTHER_SPECIES,
            Exclusion.FORM_UNKNOWN,
            Exclusion.OTHER_FORM,
            Exclusion.SIZE_UNKNOWN,
            Exclusion.OTHER_SIZE,
        ):

            def without(
                row: Observation,
                spec: IngredientSpec | None,
                rules: ReleaseRules,
                forgotten: Exclusion = forgotten,
            ) -> list[Exclusion]:
                return [reason for reason in broken_rules(row, spec, rules) if reason != forgotten]

            with (
                self.subTest(forgotten.name),
                mock.patch.object(ledger_quality, "broken_rules", without),
            ):
                found = {p.spec_id: p.price_per_kg for p in self.releases.compute(rules).prices}
                self.assertNotEqual(right, found)

    def test_refusing_a_harmless_record_changes_what_counts(self) -> None:
        rules = replace(RULES, assumed_findings=("not_found", "silent"), with_promo=True)
        right = {e.observation_id for e in self.releases.compute(rules).evidence}
        self.assertEqual({r["observation_id"] for c in TRUTH.counted.values() for r in c}, right)
        specs = self.ledger.state().specs
        for name, refuses in (
            ("size", lambda r: r.size_low is not None and specs[r.spec_id].size_low is None),
            ("quantity", lambda r: r.quantity not in (1, 500)),
            ("stock", lambda r: r.in_stock != "yes"),
            ("status", lambda r: r.status is not ReadStatus.READ),
            ("form", lambda r: r.form == "unspecified"),
            ("light pack", lambda r: r.unit == "g" and r.quantity < 250),
            ("odd pack", lambda r: r.unit == "g" and r.quantity not in (250, 500)),
            ("kind", lambda r: r.species == "UNKNOWN" and not specs[r.spec_id].species),
            ("cheap", lambda r: (r.price or 0) * {"g": 1000}.get(r.unit, 1) < 50_000 * r.quantity),
            ("small amount", lambda r: r.price < 10_000),
            ("posted date", lambda r: r.posted_date),
            ("piece", lambda r: r.piece_g_low),
            ("words", lambda r: not r.price_quote.isdigit()),
            ("large squid", lambda r: r.spec_id == "SEA07L" and r.form == "frozen"),
            ("chilled squid", lambda r: r.spec_id == "SEA07L" and r.form == "chilled"),
            ("cut fish", lambda r: r.spec_id == "FIS03"),
            ("wings", lambda r: r.spec_id == "MEA06" and r.form == "unspecified"),
            ("wings match", lambda r: r.spec_id == "MEA06" and r.status is ReadStatus.MATCH),
            ("beef promo", lambda r: r.spec_id == "MEA03" and r.promo),
            ("clam 1 kg", lambda r: r.spec_id == "SEA11" and r.quantity == 1),
            ("steamed stock", lambda r: r.spec_id == "SEA06" and r.in_stock == "no"),
            ("fish by AI", lambda r: r.spec_id == "FIS01" and r.read_method == "ai_reader"),
            ("fish size", lambda r: r.spec_id == "FIS01" and r.size_low is None),
            (
                "crab size",
                lambda r: r.spec_id == "SEA05" and r.size_low > 300 and r.size_high < 700,
            ),
            ("long name", lambda r: len(r.product_name) > 40),
            ("punctuation", lambda r: set(r.product_name) & set(',()"')),
        ):

            def stricter(
                row: Observation, spec: IngredientSpec | None, rules: ReleaseRules, refuses=refuses
            ) -> list[Exclusion]:
                found = broken_rules(row, spec, rules)
                # Only a row that would count: the others may lack a price or a weight.
                return found or ([Exclusion.UNREAD] if spec and refuses(row) else [])

            with (
                self.subTest(name),
                mock.patch.object(ledger_quality, "broken_rules", stricter),
            ):
                evidence = self.releases.compute(rules).evidence
                self.assertNotEqual(right, {e.observation_id for e in evidence})

    def test_skipping_the_rules_for_some_records_changes_what_counts(self) -> None:
        rules = replace(RULES, assumed_findings=("not_found", "silent"), with_promo=True)
        right = {e.observation_id for e in self.releases.compute(rules).evidence}
        about_the_goods = (
            {Exclusion.PIECE},
            {Exclusion.SEVERAL},
            {Exclusion.OTHER_KIND},
            {Exclusion.SPECIES_UNKNOWN, Exclusion.OTHER_SPECIES},
            {Exclusion.FORM_UNKNOWN, Exclusion.OTHER_FORM},
            {Exclusion.SIZE_UNKNOWN, Exclusion.OTHER_SIZE},
        )
        for name, skipped in (
            ("status", lambda r: r.status is ReadStatus.MATCH),
            ("stock", lambda r: r.in_stock == "unknown"),
            ("promo", lambda r: r.promo),
            ("method", lambda r: r.read_method == "ai_reader"),
            ("unit", lambda r: r.unit == "g"),
        ):
            for forgotten in about_the_goods:

                def laxer(
                    row: Observation,
                    spec: IngredientSpec | None,
                    rules: ReleaseRules,
                    skipped=skipped,
                    forgotten=forgotten,
                ) -> list[Exclusion]:
                    found = broken_rules(row, spec, rules)
                    return [r for r in found if r not in forgotten] if skipped(row) else found

                with (
                    self.subTest(name, rule=min(forgotten)),
                    mock.patch.object(ledger_quality, "broken_rules", laxer),
                ):
                    evidence = self.releases.compute(rules).evidence
                    self.assertNotEqual(right, {e.observation_id for e in evidence})

    def test_other_arithmetic_gives_other_prices(self) -> None:
        def low_edge(row: Observation, unit: str) -> float | None:
            return row.size_low if row.size_unit == unit else None

        rules = replace(RULES, assumed_findings=("not_found", "silent"), with_promo=True)
        right = {p.spec_id: p.price_per_kg for p in self.releases.compute(rules).prices}
        for name, other in (("median", fmean), ("size_in", low_edge)):
            with self.subTest(name), mock.patch.object(price_ledger, name, other):
                found = {p.spec_id: p.price_per_kg for p in self.releases.compute(rules).prices}
                self.assertNotEqual(right, found)

    def test_the_specifications_are_those_of_price_set_v2(self) -> None:
        specs = self.ledger.state().specs
        self.assertEqual(set(price_set.SPECS), set(specs))
        for name, spec in price_set.SPECS.items():
            stored = specs[name]
            self.assertEqual(
                (
                    spec.label,
                    set(spec.forms),
                    spec.low,
                    spec.high,
                    spec.unit,
                    spec.species or "",
                    spec.grade,
                ),
                (
                    stored.label,
                    set(stored.forms),
                    stored.size_low,
                    stored.size_high,
                    stored.size_unit,
                    stored.species,
                    stored.grade,
                ),
            )

    def test_an_unknown_kind_stays_unknown(self) -> None:
        unknown = {
            link.dish_id for link in self.ledger.state().dish_ingredients if not link.spec_id
        }
        self.assertEqual({"demo/ngao", "demo/ngheu", "demo/muc"}, unknown)


class FileTests(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def manifest(self, **parts) -> Path:
        path = self.folder / "manifest.json"
        path.write_text(json.dumps(parts), "utf-8")
        return path

    def observations(self, **changes) -> Path:
        with (price_set.FOLDER / price_set.CALIBRATION).open(encoding="utf-8", newline="") as file:
            row = {**next(csv.DictReader(file)), **changes}
        with (self.folder / "rows.csv").open("w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, OBSERVATION_COLUMNS)
            writer.writeheader()
            writer.writerow(row)
        shutil.copy(DATA / "ledger/specs.csv", self.folder)
        return self.manifest(specs="specs.csv", observations=[{"file": "rows.csv"}])

    def test_values_that_cannot_be_read_are_errors(self) -> None:
        self.assertEqual((), read_manifest(self.observations()).issues)
        for changes in (
            {"price_vnd": "0"},
            {"price_vnd": "-5"},
            {"price_vnd": "nan"},
            {"price_vnd": "1e999"},
            {"price_vnd": "1e308"},
            {"quantity": "1e-320"},
            {"product_name": "Tôm \x1b[2J"},
            {"product_name": "Tôm\ndòng giả"},
            {"product_name": "Tôm \u202e"},
            {"price_vnd": "540.000đ"},
            {"quantity": "0"},
            {"size_low": "30", "size_high": "20"},
            {"size_low": "30", "size_high": ""},
            {"read_date": "28/12/2026"},
            {"read_date": ""},
            {"unit_explicit": "maybe"},
            {"ingredient_id": "SEA99"},
            {"source_url": "javascript:alert(1)"},
            {"observation_id": ""},
            {"status": "seen"},
        ):
            with self.subTest(changes):
                batch_read = read_manifest(self.observations(**changes))
                self.assertEqual((1, 0), (len(batch_read.issues), len(batch_read.observations)))

    def test_reading_a_file_does_not_turn_one_site_into_another(self) -> None:
        with (self.folder / "rights.csv").open("w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, RIGHTS_COLUMNS, restval="")
            writer.writeheader()
            for name, host in (("a", "WWW.Shop-A.example"), ("b", "faß.example")):
                writer.writerow({"seller_group": name, "host": host, "checked_date": TODAY})
        sources = read_manifest(self.manifest(rights="rights.csv")).sources
        self.assertEqual(["shop-a.example", ""], [source.site for source in sources])

    def test_a_missing_price_is_empty_not_zero(self) -> None:
        row = read_manifest(self.observations(price_vnd="")).observations[0]
        self.assertIsNone(row.price)

    def test_a_manifest_that_makes_no_sense_is_refused(self) -> None:
        (self.folder / "no_label.csv").write_text("spec_id,ingredient_id,forms\nS,i,live\n")
        deep = self.folder / "deep.json"
        deep.write_text("[" * 200_000)
        with self.assertRaises(ValidationError):
            read_manifest(deep)
        for parts in (
            {"unknown": 1},
            {"roles": "mine"},
            {"verification_share": 1.5},
            {"observations": "x"},
            {"observations": [{"file": "/etc/hosts"}]},
            {"observations": [{"file": "none.csv"}]},
            {"observations": [{"file": "a\0b"}]},
            {"observations": [{"file": "\ud800"}]},
            {"name": "x\x1b[2J"},
            {"specs": "no_label.csv"},
            {"roles": "hash", "observations": [{"file": "rows.csv", "role": "calibration"}]},
        ):
            with self.subTest(parts), self.assertRaises(ValidationError):
                read_manifest(self.manifest(**parts))

    def test_the_columns_are_those_of_the_existing_files(self) -> None:
        self.assertEqual(price_set.COLUMNS, OBSERVATION_COLUMNS)
        self.assertEqual(price_set.RIGHTS_COLUMNS, RIGHTS_COLUMNS)


class CommandLineTests(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def run_cli(self, *arguments: str) -> tuple[int, str]:
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(out):
            code = ledger_cli.main(["--ledger", str(self.folder / "l.sqlite3"), *arguments])
        return code, out.getvalue()

    def ok(self, *arguments: str) -> str:
        code, text = self.run_cli(*arguments)
        self.assertEqual(0, code, text)
        return text

    def test_the_way_through(self) -> None:
        self.assertEqual(2, self.run_cli("report")[0])
        self.ok("init")
        self.assertIn("chưa lưu", self.ok("import", str(MANIFEST), "--dry-run"))
        self.assertIn(f"{TRUTH.observations} quan sát", self.ok("import", str(MANIFEST)))
        self.assertIn("PASS", self.ok("validate"))
        self.assertIn("từ 3 chủ: 0/25", self.ok("report", "--as-of", TODAY))
        self.assertIn("không có giá nào", self.ok("draft", "--as-of", TODAY))
        as_v2 = ("--simulate", "silent", "not_found", "--assume-owners", "--with-promo")
        text = self.ok("draft", *as_v2, "--as-of", TODAY)
        prices = {
            line.split()[0]: line.split()[1] for line in text.splitlines() if " chủ, " in line
        }
        self.assertEqual(f"{TRUTH.v2['SEA01']:,}".replace(",", "."), prices["SEA01"])
        self.assertIn("mô phỏng", text.split("BLOCKED")[1])
        name = text.splitlines()[0]
        self.assertIn("[TÍNH] GC001", self.ok("trace", "SEA01", "--release", name))
        self.assertIn(name, self.ok("releases"))
        self.assertIn(SHOP, self.ok("sources"))
        wanted = ("rights", SHOP, "--evidence", "x")
        for wrong in ((), ("--terms", "--consent")):  # one basis, and it has to be named
            with self.assertRaises(SystemExit):
                self.run_cli(*wanted, *wrong)
        self.assertIn("không cho phép rõ ràng", self.run_cli(*wanted, "--terms")[1])
        self.ok("rights", SHOP, "--consent", "--evidence", "thư đồng ý")
        company = ("--verified-by", "tax_code", "--evidence", "MST 0123456787, trang liên hệ")
        self.ok("owner", "chu", SHOP, *company)
        self.assertIn("một chủ chỉ có một mã", self.run_cli("owner", "c", OTHER_SHOP, *company)[1])
        self.assertIn("xác minh bằng tax_code", self.ok("sources"))
        self.assertIn("http", self.ok("sample", "--size", "2", "--seed", "1"))
        self.ok("review", "GC001", "match")
        self.ok("correct", "GC001", "--reason", "thử")
        self.assertIn("correction", self.ok("history"))
        self.assertEqual(2, self.run_cli("publish", name, "--note", "x")[0])
        self.assertEqual(1, self.run_cli("approve", name, "--content", "0" * 10, "--note", "x")[0])
        copy = self.ok("backup").split(": ", 1)[1].strip()
        self.assertIn("PASS", self.ok("verify-backup", copy))
        self.assertEqual(2, self.run_cli("restore", copy)[0])
        self.assertIn("Bản đang có hiệu lực: không có", self.ok("restore", copy, "--replace"))
        self.assertIn("PASS", self.ok("validate"))

    def test_nothing_steers_the_terminal(self) -> None:
        self.ok("init")
        code, text = self.run_cli("--actor", "x\x1b[2J", "history")
        self.assertEqual(2, code)
        self.assertNotIn("\x1b", text)
        with closing(sqlite3.connect(self.folder / "l.sqlite3")) as connection, connection:
            connection.execute(
                "INSERT INTO ledger_events VALUES (1, 'x', 'x', '\x1b[2J\nPASS', 'x')"
            )
        text = self.ok("history")
        self.assertIn("\\x1b[2J\\nPASS", text)
        self.assertEqual(1, len(text.splitlines()))

    def test_a_damaged_ledger_fails_validation(self) -> None:
        self.ok("init")
        path = self.folder / "l.sqlite3"
        path.write_bytes(path.read_bytes()[:9000])
        code, text = self.run_cli("validate")
        self.assertEqual(1, code, text)
        self.assertIn("FAIL", text)

    def test_a_bad_file_changes_nothing(self) -> None:
        self.ok("init")
        shutil.copytree(DATA, self.folder / "data")
        rows = self.folder / "data/v2/price_evidence.csv"
        with rows.open(encoding="utf-8", newline="") as file:
            first = next(csv.DictReader(file))["price_vnd"]
        # The quotation and the price are the same number here; the second is the one that is read.
        text = rows.read_text("utf-8").replace(f",{first},{first},", f",{first},-1,", 1)
        rows.write_text(text, "utf-8")
        code, text = self.run_cli("import", str(self.folder / "data/ledger/manifest.json"))
        self.assertEqual(1, code)
        self.assertIn("price_evidence.csv:2", text)
        self.assertEqual("", self.ok("history"))

    def test_the_default_place_is_outside_the_repository(self) -> None:
        with mock.patch.dict(os.environ):
            os.environ.pop("SMART_BUFFET_LEDGER", None)
            refuse_repository(ledger_cli.default_ledger())
        inside = REPOSITORY / "docs/accuracy/data/ledger.sqlite3"
        code, text = self.run_cli("--ledger", str(inside), "init")
        self.assertEqual(2, code)
        self.assertIn("Git", text)
        self.assertFalse(inside.exists())


if __name__ == "__main__":
    unittest.main()
