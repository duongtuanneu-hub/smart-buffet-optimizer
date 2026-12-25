import copy
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from importlib import resources
from pathlib import Path

from smart_buffet.cli import main
from smart_buffet.domain.errors import ValidationError
from smart_buffet.domain.models import AllergenGroup, AllergenStatus, DishGroup, Provenance
from smart_buffet.infrastructure.csv_menu import MAX_BYTES, MAX_ROWS, parse_csv_menu
from smart_buffet.infrastructure.json_catalog import parse_catalog
from tests.support import CATALOG

HEADER = "ten_mon,nhom,gia_kg,gram_phan\n"
DEMO = resources.files("smart_buffet").joinpath("data/demo_catalog.json").read_text("utf-8")


class JsonCatalog(unittest.TestCase):
    def test_every_sourced_demo_price_has_evidence(self):
        for dish in CATALOG.restaurants[0].dishes:
            for price in filter(None, (dish.price, dish.precooked_price)):
                if price.provenance is Provenance.SOURCED:
                    self.assertTrue(price.source_label and price.observed_on, dish.id)

    def test_the_restaurant_nobody_asked_has_no_answers(self):
        for dish in CATALOG.restaurants[1].dishes:
            self.assertNotIn(AllergenStatus.NOT_REPORTED, dish.allergens.values())

    def test_bad_catalogues(self):
        def dish(**change):
            return lambda data: data["dishes"][0].update(change)

        def price(**change):
            return lambda data: data["dishes"][0]["price"].update(change)

        def restaurant(data):
            return data["restaurants"][0]

        breakages = {
            "wrong version": lambda d: d.update(format_version=2),
            "unknown key": dish(surprise=1),
            "unknown group": dish(group="x"),
            "group of wrong type": dish(group=["fish"]),
            "unknown allergen": dish(contains=["x"]),
            "text instead of bool": dish(classification_confirmed="false"),
            "price as text": price(price_per_kg="1"),
            "price of zero": price(price_per_kg=0),
            "sourced without source": price(source_label=None),
            "bad date": price(observed_on="hôm qua"),
            "repeated dish": lambda d: d["dishes"].append(d["dishes"][0]),
            "dangling dish": lambda d: restaurant(d)["tiers"][0]["dish_ids"].append("x"),
            "answer against contains": lambda d: restaurant(d)["not_reported"][
                "crustaceans"
            ].append("ghe"),
            "repeated restaurant": lambda d: d["restaurants"].append(restaurant(d)),
        }
        for name, change in breakages.items():
            data = copy.deepcopy(json.loads(DEMO))
            change(data)
            with self.subTest(name), self.assertRaises(ValidationError):
                parse_catalog(json.dumps(data))
        for text in ("", "[]", "{", "[" * 100_000):
            with self.subTest(text[:5]), self.assertRaises(ValidationError):
                parse_catalog(text)


class CsvImport(unittest.TestCase):
    def test_good_lines_survive_bad_ones(self):
        lines = (
            "Bạch tuộc nướng,nhuyen_the,320000,60",
            "Bò cuộn nấm,thit,,70",
            ",rau,30000,80",
            "Chè khúc bạch,trang_mieng,abc,120",
            "",
            "Lẩu,lau,1,1",
            "Thiếu cột,rau",
            "bạch tuộc  NƯỚNG,nhuyen_the,1,1",
        )
        menu = parse_csv_menu(("\ufeff" + HEADER + "\n".join(lines)).encode())
        self.assertEqual([d.name for d in menu.dishes], ["Bạch tuộc nướng", "Bò cuộn nấm"])
        self.assertIsNone(menu.dishes[1].price, "an empty price is unknown, not 0")
        self.assertEqual(
            [(e.line, e.column) for e in menu.errors],
            [(4, "ten_mon"), (5, "gia_kg"), (7, "nhom"), (8, "")],
        )
        self.assertEqual(len(menu.duplicates), 1)

    def test_imported_dishes_start_unverified(self):
        dish = parse_csv_menu((HEADER + "Tôm,giap_xac,1000,50\n").encode()).dishes[0]
        self.assertIs(dish.group, DishGroup.CRUSTACEAN)
        for group in AllergenGroup:
            self.assertIs(dish.allergen_status(group), AllergenStatus.UNVERIFIED)

    def test_optional_edible_ratio(self):
        text = "gram_phan,ten_mon,nhom,gia_kg,ty_le_an_duoc\n125,Ghẹ,giap_xac,769000,35\n"
        self.assertEqual(parse_csv_menu(text.encode()).dishes[0].edible_ratio, 0.35)

    def test_rejected_numbers(self):
        for number in ("0", "-5", "1.5", "1e5", "٣", "99999999999999999999"):
            menu = parse_csv_menu((HEADER + f"A,ca,{number},50\n").encode())
            self.assertEqual((len(menu.dishes), len(menu.errors)), (0, 1), number)

    def test_rejected_files(self):
        too_long = HEADER + "".join(f"M{n},ca,1,1\n" for n in range(MAX_ROWS + 1))
        for content in (
            b"",
            b"a,b\n1,2\n",
            (HEADER.strip() + ",la\n").encode(),
            b"ten_mon,nhom,gia_kg,gram_phan,nhom\n",
            HEADER.encode("utf-16"),
            (HEADER + '"mở,ca,1,1\n').encode(),
            b"x" * (MAX_BYTES + 1),
            too_long.encode(),
        ):
            with self.subTest(content[:40]), self.assertRaises(ValidationError):
                parse_csv_menu(content)


class CommandLine(unittest.TestCase):
    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(args)
        return code, out.getvalue(), err.getvalue()

    def test_text_flows(self):
        for args, expected in (
            (["list"], "Nhà hàng Mẫu"),
            (["evaluate", "--explain"], "KẾT LUẬN: Nghiêng về đáng"),
            (["evaluate", "--diner", "di-ung-giap-xac"], "Nghiêng về không đáng"),
            (["evaluate", "--restaurant", "chua-hoi", "--allergen", "milk"], "Chưa đủ dữ liệu"),
            (["compare"], "Premium hợp lý hơn"),
            (["compare", "--style", "balanced"], "Cả hai hạng đều không đáng"),
            (["what-if", "--to-capacity", "300"], "300 g"),
        ):
            with self.subTest(args):
                code, out, _ = self.run_cli(*args)
                self.assertEqual(code, 0)
                self.assertIn(expected, out)

    def test_json_flows(self):
        for command in ("compare", "what-if"):
            code, out, _ = self.run_cli(command, "--json", "--like", "muc")
            self.assertEqual(code, 0)
            json.loads(out)
        data = json.loads(self.run_cli("evaluate", "--json")[1])["evaluation"]
        self.assertEqual(data["verdict"], "leaning_worth_it")
        self.assertEqual(data["reference_value"], {"low": 426099, "base": 793275, "high": 1487391})

    def test_nothing_to_count_is_not_zero(self):
        args = ["evaluate", "--restaurant", "chua-hoi", "--allergen", "nuts"]
        data = json.loads(self.run_cli(*args, "--json")[1])["evaluation"]
        self.assertIsNone(data["reference_value"])
        self.assertIsNone(data["margin"])
        self.assertIn("chưa có món nào dùng được", self.run_cli(*args)[1])

    def test_own_menu(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "menu.csv"
            path.write_text(HEADER + "Ba chỉ bò,thit,365000,100\nLỗi,x,1,1\n", "utf-8")
            code, out, err = self.run_cli(
                "evaluate-csv", "--file", str(path), "--price", "90000", "--tax", "10"
            )
        self.assertEqual(code, 0)
        self.assertIn("99.000đ", out)
        self.assertIn("Bỏ qua dòng 3", err)

    def test_errors_are_short_and_without_a_traceback(self):
        for args in (
            ["evaluate", "--tier", "vip"],
            ["evaluate", "--capacity", "10"],
            ["evaluate", "--diner", "ai-do"],
            ["--catalog", "khong-co.json", "list"],
            ["compare", "--with-tier", "premium"],
        ):
            with self.subTest(args):
                code, out, err = self.run_cli(*args)
                self.assertEqual((code, out), (2, ""))
                self.assertTrue(err.startswith("Lỗi:"))

    def test_help_of_every_command(self):
        for command in ("list", "evaluate", "compare", "what-if", "evaluate-csv"):
            with self.subTest(command), self.assertRaises(SystemExit) as stop:
                self.run_cli(command, "--help")
            self.assertEqual(stop.exception.code, 0)
