import copy
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from importlib import resources
from pathlib import Path

from smart_buffet.cli import main
from smart_buffet.modules.menu.csv_menu import MAX_ROWS, parse_csv_menu
from smart_buffet.modules.menu.json_catalog import parse_catalog
from smart_buffet.modules.menu.limits import MAX_BYTES
from smart_buffet.shared.errors import ValidationError
from smart_buffet.shared.models import AllergenGroup, AllergenStatus, DishGroup, Provenance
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
            "answer against the group": lambda d: (
                next(x for x in d["dishes"] if x["id"] == "ghe").update(contains=[]),
                restaurant(d)["not_reported"]["crustaceans"].append("ghe"),
            ),
            "sample flag as text": lambda d: restaurant(d).update(is_sample="true"),
            "repeated diner": lambda d: d["sample_diners"].append(d["sample_diners"][0]),
            "notice of wrong type": lambda d: d.update(notice={}),
            "repeated restaurant": lambda d: d["restaurants"].append(restaurant(d)),
        }
        for name, change in breakages.items():
            data = copy.deepcopy(json.loads(DEMO))
            change(data)
            with self.subTest(name), self.assertRaises(ValidationError):
                parse_catalog(json.dumps(data))
        repeated = DEMO.replace('"contains": [', '"contains": [], "contains": [', 1)
        huge = DEMO.replace("598000", "9" * 5000, 1)
        self.assertNotIn(DEMO, (repeated, huge))
        for text in ("", "[]", "{", "[" * 100_000, repeated, huge):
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
            known = group is AllergenGroup.CRUSTACEANS
            expected = AllergenStatus.CONTAINS if known else AllergenStatus.UNVERIFIED
            self.assertIs(dish.allergen_status(group), expected)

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
            (["evaluate"], "KẾT LUẬN: Nghiêng về không đáng"),
            (["evaluate"], "Giá trị cao nhất: Nghiêng về đáng"),
            (["evaluate", "--style", "max_value"], "KẾT LUẬN: Nghiêng về đáng"),
            (["evaluate", "--diner", "di-ung-giap-xac"], "Nghiêng về không đáng"),
            (["evaluate", "--restaurant", "chua-hoi", "--allergen", "milk"], "Chưa đủ dữ liệu"),
            (["compare", "--style", "max_value"], "SO SÁNH: Premium hợp lý hơn"),
            (["compare"], "SO SÁNH: Cả hai hạng đều không đáng"),
            (["compare"], "Đối chiếu “Giá trị cao nhất”: Premium hợp lý hơn"),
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
        args = ("evaluate", "--json", "--style", "max_value")
        data = json.loads(self.run_cli(*args)[1])["evaluation"]
        self.assertEqual(data["verdict"], "leaning_worth_it")
        self.assertEqual(data["reference_value"], {"low": 426099, "base": 793275, "high": 1487391})

    def test_nothing_to_count_is_not_zero(self):
        args = ["evaluate", "--restaurant", "chua-hoi", "--allergen", "nuts"]
        data = json.loads(self.run_cli(*args, "--json")[1])["evaluation"]
        self.assertIsNone(data["reference_value"])
        self.assertIsNone(data["margin"])
        self.assertIn("chưa có món nào dùng được", self.run_cli(*args)[1])

    def test_sample_data_is_always_labelled(self):
        for command in ("evaluate", "compare", "what-if"):
            self.assertIn("dữ liệu mẫu", self.run_cli(command)[1])
            self.assertTrue(
                json.loads(self.run_cli(command, "--json")[1])["restaurant"]["is_sample"]
            )

    def test_no_total_is_presented_without_a_verdict(self):
        for command in ("compare", "what-if"):
            out = self.run_cli(command, "--allergen", "milk")[1]
            self.assertIn("chưa hỏi nhà hàng về dị ứng", out)
            self.assertIn("nhiễm chéo", out)
            self.assertNotIn("chênh lệch", out)
        data = json.loads(self.run_cli("evaluate", "--allergen", "milk", "--json")[1])
        self.assertTrue(data["evaluation"]["provisional"])
        self.assertIsNone(data["evaluation"]["sensitivity"])
        for other in data["other_styles"]:
            if other["verdict"] == "insufficient_data":
                self.assertIsNone(other["margin"])

    def test_options_without_effect_are_announced(self):
        self.assertIn("mức yêu thích", self.run_cli("evaluate", "--like", "muc")[2])
        self.assertEqual(
            self.run_cli("evaluate", "--like", "muc", "--style", "personalized")[2], ""
        )

    def test_the_short_answer_keeps_the_cautions_and_folds_the_rest(self):  # D-51, D-52
        args = ("evaluate", "--restaurant", "chua-hoi", "--allergen", "crustaceans")
        short, full = self.run_cli(*args)[1], self.run_cli(*args, "--explain")[1]
        self.assertEqual(short.count("  [Cao]") + short.count("  [Trung bình]"), 1)
        self.assertIn("câu khác, xem bằng --explain", short)
        for caution in ("nhiễm chéo", "dữ liệu mẫu", "vì thiếu thông tin"):
            self.assertIn(caution, short)
        self.assertNotIn("câu khác, xem bằng", full)
        self.assertIn("MÓN KHÔNG DÙNG ĐỂ TÍNH", full)
        self.assertNotIn("đầu tiên", self.run_cli("evaluate")[1])
        self.assertIn("Điểm hòa vốn đầu tiên", self.run_cli("evaluate", "--explain")[1])

    def test_answers_move_the_next_question(self):
        args = ["evaluate", "--restaurant", "chua-hoi", "--allergen", "crustaceans", "--json"]

        def first(*answers):
            data = json.loads(self.run_cli(*args, *answers)[1])
            return data["questions"][0]["dish_ids"][0]

        one = first()
        two = first("--answer", f"{one}:crustaceans=khong")
        self.assertNotEqual(one, two)
        self.assertNotIn(
            first("--answer", f"{one}:crustaceans=co", "--answer", f"{two}:crustaceans=khong-ro"),
            (one, two),
        )

    def test_rating(self):
        args = ("what-if", "--style", "personalized", "--to-rate", "Mực nướng sa tế=5", "--json")
        data = json.loads(self.run_cli(*args)[1])
        self.assertNotEqual(data["before"]["menu"], data["after"]["menu"])

    def test_an_ambiguous_dish_is_not_guessed(self):
        data = json.loads(DEMO)
        names = {"cua": "Súp cua", "ghe": "Cua"}
        for dish in data["dishes"]:
            dish["name"] = names.get(dish["id"], dish["name"])
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "catalog.json"
            path.write_text(json.dumps(data), "utf-8")
            code, _, err = self.run_cli("--catalog", str(path), "evaluate", "--avoid", "cua")
        self.assertEqual(code, 2)
        self.assertIn("name of another", err)

    def run_csv(self, rows, *args):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "menu.csv"
            path.write_text(HEADER + rows, "utf-8")
            return self.run_cli("evaluate-csv", "--file", str(path), *args)

    def test_only_dishes_that_matter_are_blamed(self):
        rows = "Rau A,rau,10000,100\nBo B,thit,900000,100\nBo C,thit,300000,100\n"
        args = ["--price", "200000", "--style", "max_value", "--allergen", "milk", "--json"]
        args += ["--answer", "Bo B:milk=khong-ro", "--answer", "Bo C:milk=khong"]
        data = json.loads(self.run_csv(rows, *args)[1])
        codes = [gap["code"] for gap in data["evaluation"]["gaps"]]
        self.assertEqual(codes, ["allergens_unanswered"])

    def test_sensitivity_admits_when_data_would_run_out(self):
        rows = "Bo A,thit,{},100\nBo B,thit,{},100\n"
        args = ["--price", "100000", "--capacity", "300", "--style", "max_value", "--json"]
        args += ["--allergen", "milk", "--answer", "Bo A:milk=khong"]
        data = json.loads(self.run_csv(rows.format(900000, 2000000), *args)[1])["evaluation"]
        self.assertEqual(data["sensitivity"]["verdict_after_down"], "insufficient_data")
        cheaper = json.loads(self.run_csv(rows.format(675000, 1500000), *args)[1])["evaluation"]
        self.assertEqual(cheaper["verdict"], "insufficient_data")

    def test_an_answered_allergen_is_not_asked_again(self):
        args = ["--price", "100000", "--allergen", "crustaceans", "--allergen", "fish"]
        args += ["--answer", "Cơm:crustaceans=khong"]
        out = self.run_csv("Cơm,tinh_bot,900000,100\n", *args)[1]
        self.assertIn("chế biến chung với cá không?", out)

    def test_missing_weight_is_asked_first_when_it_blocks(self):
        rows = "Bo A,thit,300000,100\nBo B,thit,900000,\nBo C,thit,900000,\n"
        data = json.loads(self.run_csv(rows, "--price", "300000", "--json")[1])
        self.assertEqual(data["questions"][0]["topic"], "portion_weight")

    def test_a_value_that_dips_later_is_explained(self):
        self.assertIn("có lúc lại chưa đạt", self.run_cli("evaluate", "--capacity", "470")[1])
        self.assertNotIn("có lúc lại chưa đạt", self.run_cli("evaluate", "--capacity", "600")[1])

    def test_what_if_shows_the_max_value_reference(self):
        self.assertIn(
            "Đối chiếu “Giá trị cao nhất”", self.run_cli("what-if", "--to-capacity", "300")[1]
        )
        self.assertNotIn("Đối chiếu", self.run_cli("what-if", "--to-style", "max_value")[1])

    def test_own_menu(self):
        rows = "Ba chỉ bò,thit,365000,100\nLỗi,x,1,1\n"
        code, out, err = self.run_csv(rows, "--price", "90449", "--tax", "10", "--precooked")
        self.assertEqual(code, 0)
        self.assertIn("99.494đ", out)
        self.assertNotIn("dữ liệu mẫu", out)
        self.assertIn("Bỏ qua dòng 3", err)
        self.assertIn("giả định đó không có tác dụng", out)

    def test_dishes_can_be_named(self):
        rows = "Ba chỉ bò,thit,365000,100\nGhẹ,giap_xac,5000,100\n"
        code, out, _ = self.run_csv(rows, "--price", "90000", "--avoid", "ba chỉ  BÒ", "--explain")
        self.assertEqual(code, 0)
        self.assertIn("Ba chỉ bò: bạn chọn không ăn", out)

    def test_a_verdict_without_any_usable_dish_is_explained(self):
        args = ("--price", "90000000", "--allergen", "crustaceans")
        out = self.run_csv("Ghẹ,giap_xac,5000,100\n", *args)[1]
        self.assertIn("mọi món của vé này đều bị loại", out)
        out = self.run_csv("Cơm,tinh_bot,5000,100\n", *args)[1]
        self.assertIn("chưa rõ về dị ứng", out)

    def test_errors_are_short_and_without_a_traceback(self):
        for args in (
            ["evaluate", "--tier", "vip"],
            ["evaluate", "--capacity", "10"],
            ["evaluate", "--diner", "ai-do"],
            ["--catalog", "khong-co.json", "list"],
            ["compare", "--with-tier", "premium"],
            ["evaluate", "--rate", "muc=6"],
            ["evaluate", "--rate", "muc"],
            ["evaluate", "--answer", "muc=khong"],
            ["evaluate", "--answer", "muc:milk=safe"],
            ["evaluate", "--answer", "ghe:crustaceans=khong"],
            ["evaluate", "--answer", "khong-co:milk=khong"],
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
