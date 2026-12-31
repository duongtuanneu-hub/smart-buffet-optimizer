import os
import sqlite3
import subprocess
import sys
import tempfile
import threading
import unittest
from contextlib import closing
from dataclasses import replace
from pathlib import Path

from smart_buffet.core.migrations import load_migrations, migrate
from smart_buffet.modules.menu.memory import InMemoryRestaurants
from smart_buffet.modules.menu.models import Restaurant
from smart_buffet.modules.menu.repository import APPLICATION_ID, MIGRATIONS, SqliteRestaurants
from smart_buffet.modules.menu.seeding import seed
from smart_buffet.modules.menu.service import DishChanges, DishEntry, MenuEditor
from smart_buffet.modules.optimizer.service import TicketAdvisor, TicketRequest
from smart_buffet.modules.profile_qa.service import record_allergen_answer
from smart_buffet.shared.errors import (
    ConflictError,
    NotFoundError,
    StorageBusyError,
    StorageError,
    ValidationError,
)
from smart_buffet.shared.models import AllergenGroup, AllergenStatus, DishGroup
from tests.support import CATALOG, diner

CRUSTACEANS = AllergenGroup.CRUSTACEANS
TABLES = ("restaurants", "dishes", "dish_prices", "dish_allergens", "ticket_tiers", "tier_dishes")


class DatabaseCase(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        # A space, an accent and a "?" must not break the database address.
        self.path = Path(folder.name) / "dữ liệu ?" / "test.sqlite3"

    def open(self, **options):
        return SqliteRestaurants.open(self.path, **options)

    def sql(self, statement, *values):
        with closing(sqlite3.connect(self.path)) as connection:
            connection.execute("PRAGMA foreign_keys = ON")
            rows = connection.execute(statement, values).fetchall()
            connection.commit()
            return rows

    def contents(self):
        return {table: self.sql(f"SELECT * FROM {table} ORDER BY 1, 2, 3") for table in TABLES}


class Storing(DatabaseCase):
    def setUp(self):
        super().setUp()
        self.store = self.open()
        seed(self.store, CATALOG.restaurants)
        self.editor = MenuEditor(self.store)

    def test_everything_survives_a_restart(self):
        for restaurant in CATALOG.restaurants:
            self.assertEqual(self.open().get(restaurant.id), restaurant)

    def test_the_verdict_is_the_same_from_disk_and_from_memory(self):
        request = TicketRequest("chua-hoi", "premium", diner(450, CRUSTACEANS))
        self.assertEqual(
            TicketAdvisor(self.store).advise(request),
            TicketAdvisor(InMemoryRestaurants(CATALOG.restaurants)).advise(request),
        )

    def test_seeding_again_changes_nothing(self):
        self.editor.update_dish("mau", "ghe", DishChanges(price_per_kg=500000))
        self.editor.remove_dish("mau", "cua")
        before = self.contents()
        self.assertEqual(seed(self.open(), CATALOG.restaurants), 0)
        self.assertEqual(self.contents(), before)

    def test_edits_are_stored_and_touch_one_restaurant(self):
        other = self.store.get("chua-hoi")
        self.editor.update_dish(
            "mau", "ghe", DishChanges(name="Ghẹ rang me", portion_g=99.5, tier_ids=["standard"])
        )
        self.editor.remove_dish("mau", "cua")
        restaurant = self.open().get("mau")
        self.assertEqual(restaurant.dish("ghe").name, "Ghẹ rang me")
        self.assertEqual(restaurant.dish("ghe").portion_g, 99.5)
        self.assertIn("ghe", restaurant.tier("standard").dish_ids)
        self.assertNotIn("ghe", restaurant.tier("premium").dish_ids)
        with self.assertRaises(NotFoundError):
            restaurant.dish("cua")
        for table in ("dish_prices", "dish_allergens", "tier_dishes"):
            left = f"SELECT count(*) FROM {table} WHERE restaurant_id = 'mau' AND dish_id = 'cua'"
            self.assertEqual(self.sql(left), [(0,)], table)
        self.assertEqual(self.store.get("chua-hoi"), other)

    def test_an_unchanged_answer_keeps_its_date(self):
        self.sql("UPDATE dish_allergens SET recorded_at = 'long ago'")
        dish = self.store.get("mau").dish("suon-heo")
        self.assertIs(dish.allergen_status(CRUSTACEANS), AllergenStatus.NOT_REPORTED)
        record_allergen_answer(
            self.store, "mau", "suon-heo", AllergenGroup.MILK, AllergenStatus.UNANSWERED
        )
        dates = dict(
            self.sql(
                "SELECT allergen, recorded_at FROM dish_allergens"
                " WHERE restaurant_id = 'mau' AND dish_id = 'suon-heo'"
            )
        )
        self.assertEqual(dates["crustaceans"], "long ago")
        self.assertNotEqual(dates["milk"], "long ago")

    def test_a_removed_name_can_be_used_again(self):
        name = self.store.get("mau").dish("cua").name
        self.editor.remove_dish("mau", "cua")
        self.editor.update_dish("mau", "ghe", DishChanges(name=name))
        self.assertEqual(self.open().get("mau").dish("ghe").name, name)

    def test_a_failure_in_the_middle_rolls_everything_back(self):
        before = self.contents()
        entries = [DishEntry("Món một", DishGroup.MEAT), DishEntry("Món hai", DishGroup.MEAT)]
        self.sql(
            "CREATE TRIGGER fail BEFORE INSERT ON dishes WHEN NEW.name = 'Món hai'"
            " BEGIN SELECT raise(ABORT, 'disk trouble'); END"
        )
        with self.assertRaises(StorageError):
            self.editor.import_dishes("mau", entries)
        self.assertEqual(self.contents(), before)
        self.sql("DROP TRIGGER fail")
        self.editor.import_dishes("mau", entries)
        self.assertEqual(self.store.get("mau").dishes[-1].name, "Món hai")

    def test_a_rejected_edit_writes_nothing(self):
        before = self.contents()
        with self.assertRaises(ValidationError):
            self.editor.update_dish("mau", "ghe", DishChanges(portion_g=-1))
        with self.assertRaises(ConflictError):
            record_allergen_answer(
                self.store, "mau", "ghe", CRUSTACEANS, AllergenStatus.NOT_REPORTED
            )
        self.assertEqual(self.contents(), before)

    def test_restaurant_ids_and_names_are_unique(self):
        for restaurant in (
            Restaurant("mau", "Tên khác", (), ()),
            Restaurant("khac", CATALOG.restaurants[0].name.upper(), (), ()),
        ):
            with self.assertRaises(ConflictError):
                self.store.add(restaurant)
        with self.assertRaises(NotFoundError):
            self.store.get("' OR 1=1 --")

    def test_pages(self):
        for name in ("Bếp B", "bếp a", "Bếp C"):
            self.editor.create_restaurant(name)
        page = self.store.summaries(limit=2, offset=1)
        everything = self.store.summaries(limit=100)
        self.assertEqual((len(page.items), page.total), (2, 5))
        self.assertEqual(page.items, everything.items[1:3])
        names = [item.name for item in everything.items]
        self.assertLess(names.index("bếp a"), names.index("Bếp B"))
        sample = next(item for item in everything.items if item.id == "mau")
        self.assertEqual(sample.dish_count, len(CATALOG.restaurants[0].dishes))
        in_memory = InMemoryRestaurants([self.store.get(i.id) for i in everything.items])
        self.assertEqual(in_memory.summaries(100), everything)

    def test_loading_takes_the_same_number_of_queries_for_any_menu(self):
        def queries(restaurant_id):
            seen = []
            connect = sqlite3.connect

            def traced(*args, **kwargs):
                connection = connect(*args, **kwargs)
                connection.set_trace_callback(seen.append)
                return connection

            sqlite3.connect = traced
            try:
                self.store.get(restaurant_id)
            finally:
                sqlite3.connect = connect
            return len(seen)

        empty = self.editor.create_restaurant("Trống").id
        self.assertEqual(queries(empty), queries("mau"))


class Concurrency(DatabaseCase):
    def test_two_edits_at_once_both_count(self):
        store = self.open()
        restaurant_id = MenuEditor(store).create_restaurant("Đông khách").id
        failures = []

        def add(worker):
            try:
                editor = MenuEditor(SqliteRestaurants(self.path))
                for number in range(10):
                    entry = DishEntry(f"Món {worker}-{number}", DishGroup.MEAT)
                    editor.import_dishes(restaurant_id, [entry])
            except Exception as error:
                failures.append(error)

        threads = [threading.Thread(target=add, args=(n,)) for n in range(4)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.assertEqual(failures, [])
        self.assertEqual(len(store.get(restaurant_id).dishes), 40)

    def test_a_long_lock_is_reported_and_reading_still_works(self):
        store = self.open(busy_timeout_s=0.05)
        seed(store, CATALOG.restaurants)
        with closing(sqlite3.connect(self.path, isolation_level=None)) as other:
            other.execute("BEGIN IMMEDIATE")
            with self.assertRaises(StorageBusyError):
                MenuEditor(store).create_restaurant("Mới")
            self.assertEqual(store.get("mau"), CATALOG.restaurants[0])

    def test_opening_again_keeps_the_lock_of_a_running_write(self):
        self.open()
        # In WAL mode the lock is in the "-shm" file, so closing the database file proves nothing.
        self.sql("PRAGMA journal_mode = DELETE")
        attempt = (
            "import sqlite3, sys;"
            "sqlite3.connect(sys.argv[1], timeout=0, isolation_level=None).execute('BEGIN IMMEDIATE')"
        )
        with closing(sqlite3.connect(self.path, isolation_level=None)) as writer:
            writer.execute("BEGIN IMMEDIATE")
            with self.assertRaises(StorageBusyError):
                self.open(busy_timeout_s=0)
            other = subprocess.run(
                [sys.executable, "-c", attempt, str(self.path)], capture_output=True, timeout=60
            )
            self.assertIn(b"database is locked", other.stderr)

    def test_opening_waits_for_whoever_blocks_the_switch_to_wal(self):
        self.open()
        self.sql("PRAGMA journal_mode = DELETE")
        reader = sqlite3.connect(self.path, isolation_level=None, check_same_thread=False)
        with closing(reader):
            reader.execute("BEGIN")
            reader.execute("SELECT count(*) FROM dishes").fetchone()
            with self.assertRaises(StorageBusyError):
                self.open(busy_timeout_s=0.05)
            release = threading.Timer(0.3, reader.execute, ["COMMIT"])
            release.start()
            self.open()
            release.join()
        self.assertEqual(self.sql("PRAGMA journal_mode"), [("wal",)])

    def test_processes_starting_together_create_one_database(self):
        code = (
            "import sys; from pathlib import Path;"
            "from smart_buffet.modules.menu.repository import SqliteRestaurants;"
            "from smart_buffet.modules.menu.json_catalog import load_demo_catalog;"
            "from smart_buffet.modules.menu.seeding import seed;"
            "seed(SqliteRestaurants.open(Path(sys.argv[1])), load_demo_catalog().restaurants)"
        )
        source = Path(__file__).resolve().parents[1] / "src"
        running = [
            subprocess.Popen(
                [sys.executable, "-c", code, str(self.path)],
                env={"PYTHONPATH": str(source)},
                stderr=subprocess.PIPE,
            )
            for _ in range(4)
        ]
        for process in running:
            _, errors = process.communicate(timeout=60)
            self.assertEqual(process.returncode, 0, errors.decode())
        for restaurant in CATALOG.restaurants:
            self.assertEqual(self.open().get(restaurant.id), restaurant)


class Migrating(DatabaseCase):
    def connect(self):
        self.path.parent.mkdir(exist_ok=True)
        connection = sqlite3.connect(self.path, isolation_level=None)
        self.addCleanup(connection.close)
        return connection

    def test_opening_twice_keeps_version_and_data(self):
        seed(self.open(), CATALOG.restaurants)
        before = self.contents()
        self.open()
        self.assertEqual(self.contents(), before)
        self.assertEqual(self.sql("PRAGMA user_version"), [(len(load_migrations(MIGRATIONS)),)])

    def test_an_old_database_is_upgraded_with_its_data(self):
        first = "CREATE TABLE a (x TEXT);\n-- a ; in a comment\nINSERT INTO a VALUES ('old; data');"
        second = "ALTER TABLE a ADD COLUMN y TEXT DEFAULT 'new';\n"
        connection = self.connect()
        self.assertEqual(migrate(connection, [first], APPLICATION_ID), 1)
        self.assertEqual(migrate(connection, [first, second], APPLICATION_ID), 2)
        self.assertEqual(connection.execute("SELECT * FROM a").fetchall(), [("old; data", "new")])

    def test_a_failed_step_leaves_the_previous_version(self):
        first = "CREATE TABLE a (x TEXT);"
        broken = "CREATE TABLE b (x TEXT);\nINSERT INTO nowhere VALUES (1);"
        connection = self.connect()
        with self.assertRaises(sqlite3.Error):
            migrate(connection, [first, broken], APPLICATION_ID)
        names = connection.execute("SELECT name FROM sqlite_master").fetchall()
        self.assertEqual(names, [("a",)])
        self.assertEqual(connection.execute("PRAGMA user_version").fetchone(), (1,))
        with self.assertRaises(StorageError):
            migrate(connection, [first, "CREATE TABLE c (x TEXT)"], APPLICATION_ID)

    def test_foreign_and_newer_databases_are_left_alone(self):
        self.connect().execute("CREATE TABLE theirs (x TEXT)")
        with self.assertRaises(StorageError):
            self.open()
        self.assertEqual(self.sql("SELECT name FROM sqlite_master"), [("theirs",)])
        self.path = self.path.with_name("newer.sqlite3")
        self.open()
        self.sql("PRAGMA user_version = 99")
        with self.assertRaises(StorageError):
            self.open()

    def test_a_file_that_is_not_a_database_is_not_replaced(self):
        self.path.parent.mkdir()
        self.path.write_text("my notes, not a database, and long enough to be read as one" * 20)
        before = self.path.read_bytes()
        with self.assertRaises(StorageError):
            self.open()
        self.assertEqual(self.path.read_bytes(), before)


class Integrity(DatabaseCase):
    def setUp(self):
        super().setUp()
        self.store = self.open()
        seed(self.store, CATALOG.restaurants)

    def test_the_database_itself_rejects_broken_rows(self):
        for statement in (
            "INSERT INTO tier_dishes VALUES ('mau', 'premium', 'ghost', 99)",
            "UPDATE dishes SET edible_ratio = 2",
            "UPDATE dishes SET portion_g = 'nhiều'",
            "UPDATE dish_prices SET price_per_kg = 0",
            "UPDATE dish_allergens SET status = 'safe'",
            "UPDATE dish_prices SET provenance = 'sourced', source_label = NULL",
            "UPDATE dishes SET name_key = 'same'",
        ):
            with self.subTest(statement), self.assertRaises(sqlite3.IntegrityError):
                self.sql(statement)

    def test_a_dish_cannot_be_served_by_another_restaurant(self):
        restaurant = MenuEditor(self.store).create_restaurant("Khác")
        with self.assertRaises(ValidationError):
            MenuEditor(self.store).add_tier(restaurant.id, "Vé", 1000, dish_ids=["ghe"])

    def test_data_broken_by_hand_gives_no_answer(self):
        self.sql("UPDATE dishes SET dish_group = 'dragon' WHERE id = 'ghe'")
        with self.assertRaises(StorageError):
            self.store.get("mau")

    def test_a_forged_answer_does_not_make_shellfish_eligible(self):
        self.sql("UPDATE dish_allergens SET status = 'not_reported' WHERE dish_id = 'ghe'")
        dish = self.store.get("mau").dish("ghe")
        self.assertIs(dish.allergen_status(CRUSTACEANS), AllergenStatus.CONTAINS)

    def test_a_deleted_file_is_not_silently_started_again(self):
        self.path.unlink()
        with self.assertRaises(StorageError):
            self.store.get("mau")
        self.assertFalse(self.path.exists())

    @unittest.skipIf(os.name == "nt", "Windows has no such permissions")
    def test_only_the_owner_can_read_the_files(self):
        with closing(sqlite3.connect(self.path)) as connection:
            connection.execute("SELECT count(*) FROM dishes").fetchone()
            files = list(self.path.parent.iterdir())
            self.assertGreater(len(files), 1)
            for file in files:
                self.assertEqual(file.stat().st_mode & 0o077, 0, file.name)

    def test_nothing_about_a_diner_has_a_place_here(self):
        columns = {row[1] for table in TABLES for row in self.sql(f"PRAGMA table_info({table})")}
        self.assertFalse(columns & {"capacity_g", "stars", "profile", "avoided", "diner"})

    def test_an_update_cannot_rename_the_restaurant(self):
        for store in (self.store, InMemoryRestaurants(CATALOG.restaurants)):
            with self.assertRaises(ValueError):
                store.update("mau", lambda r: replace(r, name="Khác"))


if __name__ == "__main__":
    unittest.main()
