"""The diary of real meals: what it refuses, and when it may give a figure. All rows are made up."""

import contextlib
import csv
import io
import tempfile
import unittest
from pathlib import Path

from accuracy import field
from accuracy.field import DISH_COLUMNS, DISHES, MEAL_COLUMNS, MEALS

MEAL = dict.fromkeys(MEAL_COLUMNS, "") | {
    "ma_bua": "B1",
    "ma_quan": "Q1",
    "nguoi_an": "N1",
    "tap": "kiem",
    "thang": "202601",
    "gia_ve_tra": "499000",
    "ket_luan_app": "dang",
    "app_thap": "100000",
    "app_uoc_tinh": "200000",
    "app_cao": "300000",
    "ghi_truoc_khi_an": "co",
    "da_xem_ket_luan": "khong",
    "ghi_du_mon": "co",
    "dang_tien": "5",
}
# 200 g of raw prawns at 1,000,000 a kg: worth 200,000. Half is shell.
DISH = dict.fromkeys(DISH_COLUMNS, "") | {
    "ma_bua": "B1",
    "mon": "tom-su",
    "dang_hang": "song",
    "so_phan": "4",
    "so_phan_cach": "dem",
    "khoi_luong_g": "200",
    "khoi_luong_cach": "can",
    "can_luc": "truoc_nau",
    "bo_di_g": "100",
    "bo_di_cach": "can",
    "bo_di_can_luc": "truoc_nau",
    "an_het": "co",
    "gia_moi_kg": "1000000",
}


def meals(count, **changed):
    """Meals over 3 diners and 5 restaurants."""
    return [
        MEAL
        | {"ma_bua": f"B{i + 1}", "ma_quan": f"Q{i % 5 + 1}", "nguoi_an": f"N{i % 3 + 1}"}
        | changed
        for i in range(count)
    ]


def one_dish_each(rows, **changed):
    return [DISH | {"ma_bua": row["ma_bua"]} | changed for row in rows]


class FieldTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def write(self, meal_rows=(MEAL,), dish_rows=(DISH,), **format):
        for name, columns, rows in (
            (MEALS, MEAL_COLUMNS, meal_rows),
            (DISHES, DISH_COLUMNS, dish_rows),
        ):
            with (self.folder / name).open("w", encoding="utf-8", newline="") as file:
                writer = csv.DictWriter(file, columns, **format)
                writer.writeheader()
                writer.writerows(rows)

    def run_command(self, command="check"):
        with contextlib.redirect_stdout(io.StringIO()) as printed:
            status = field.main([command, "--folder", str(self.folder)])
        return status, printed.getvalue()

    def findings(self, meal_rows, dish_rows=(), chosen="kiem"):
        self.write(meal_rows, dish_rows)
        diary = field.read(self.folder)
        self.assertEqual(diary.errors, 0, diary.problems)
        return [str(finding) for finding in field.findings_of(diary, chosen)]

    def one(self, start, *arguments, **options):
        found = [f for f in self.findings(*arguments, **options) if f.startswith(start)]
        self.assertEqual(len(found), 1, found)
        return found[0]


class Check(FieldTest):
    def assert_refused(self, message, meal=None, dish=None):
        self.write([MEAL | (meal or {})], [DISH | (dish or {})])
        status, printed = self.run_command()
        self.assertEqual(status, 1)
        self.assertIn(message, printed)
        return printed

    def test_good_rows_pass(self):
        self.write()
        self.assertEqual(self.run_command()[0], 0)

    def test_the_templates_hold_only_the_header(self):
        for name, columns in ((MEALS, MEAL_COLUMNS), (DISHES, DISH_COLUMNS)):
            text = (field.TEMPLATES / name).read_text("utf-8")
            self.assertEqual(text, ",".join(columns) + "\n")

    def test_the_example_in_the_protocol_is_valid(self):
        text = (field.TEMPLATES.parent / "FIELD_PROTOCOL.md").read_text("utf-8")
        example = text.partition("```text\n")[2].partition("```")[0]
        for part in example.strip().split("\n\n"):
            name, _, rows = part.partition("\n")
            header = (field.TEMPLATES / name).read_text("utf-8")
            (self.folder / name).write_text(header + rows + "\n", encoding="utf-8")
        status, printed = self.run_command("metrics")
        self.assertEqual(status, 0, printed)
        self.assertIn("1 bữa (1 kiểm, 0 chỉnh), 2 dòng món, 1 dòng có cân", printed)

    def test_the_default_folder_is_ignored_by_git(self):
        root = field.TEMPLATES.parents[2]
        ignored = (root / ".gitignore").read_text("utf-8").splitlines()
        self.assertIn(f"{field.PRIVATE.relative_to(root).as_posix()}/", ignored)

    def test_missing_files_are_explained(self):
        for command in ("check", "metrics"):
            status, printed = self.run_command(command)
            self.assertEqual(status, 1)
            self.assertEqual(printed.count("chưa có file"), 2)

    def test_everything_but_the_codes_and_the_set_may_be_blank(self):
        required = ("ma_bua", "ma_quan", "nguoi_an", "tap", "mon")
        self.write(
            [{k: v if k in required else "" for k, v in MEAL.items()}],
            [{k: v if k in required else "" for k, v in DISH.items()}],
        )
        self.assertEqual(self.run_command()[0], 0)
        self.assert_refused("nguoi_an đang trống", meal={"nguoi_an": ""})

    def test_bad_meals(self):
        for changed in (
            {"tap": "holdout"},
            {"thang": "2026-12-28"},
            {"thang": "202613"},
            {"thang": "209901"},
            {"gia_ve_tra": "499.000"},
            {"gia_ve_tra": "499"},
            {"gia_ve_tra": "0"},
            {"dang_tien": "6"},
            {"do_no": "0"},
            {"da_xem_ket_luan": "yes"},
            {"ket_luan_app": "worth_it"},
        ):
            with self.subTest(changed):
                self.assert_refused(f"{next(iter(changed))} phải là", meal=changed)
        self.assert_refused("app_thap <= app_uoc_tinh", meal={"app_cao": "150000"})

    def test_bad_dishes(self):
        for changed in (
            {"so_phan": "0"},
            {"so_phan_cach": "can"},
            {"khoi_luong_cach": "dem"},
            {"khoi_luong_g": "1.290"},
            {"khoi_luong_g": "12,5"},
            {"khoi_luong_g": "-5"},
            {"can_luc": "co"},
        ):
            with self.subTest(changed):
                self.assert_refused(f"{next(iter(changed))} phải là", dish=changed)
        self.assert_refused("cùng điền", dish={"khoi_luong_cach": ""})
        self.assert_refused("cùng điền", dish={"so_con": "3"})
        self.assert_refused("nhỏ hơn khoi_luong_g", dish={"bo_di_g": "200"})
        self.assert_refused("hap_san", dish={"dang_hang": "hap_san"})
        self.assert_refused("ma_bua không có", dish={"ma_bua": "B2"})

    def test_a_repeated_meal(self):
        self.write([MEAL, MEAL])
        self.assertEqual(self.run_command()[0], 1)

    def test_a_pasted_weighing_is_pointed_out(self):
        self.write(dish_rows=[DISH, DISH | {"khoi_luong_g": "201"}])
        self.assertNotIn("giống hệt", self.run_command()[1])
        self.write(dish_rows=[DISH, DISH])
        status, printed = self.run_command()
        self.assertEqual(status, 0)
        self.assertIn("giống hệt dòng 2", printed)

    def test_a_dish_nobody_knows_is_worth_a_second_look(self):
        self.write(dish_rows=[DISH | {"mon": "Món của Lan"}])
        self.assertIn("không để tên người", self.run_command()[1])

    def test_personal_data_is_refused_and_not_repeated(self):
        for text in (
            "viết cho ai.do@example.com",
            "gọi 0900 000 000",
            "gọi +84900000000",
            "xem https://example.com/a",
            "Dị ứng tôm",
            "bi di ung",
            "có bệnh nền",
        ):
            with self.subTest(text):
                printed = self.assert_refused("ghi_chu có vẻ chứa", meal={"ghi_chu": text})
                self.assertNotIn(text, printed)
        self.assert_refused("mon có vẻ chứa", dish={"mon": "món cho người dị ứng"})
        for changed in ({"nguoi_an": "Nguyen Van A"}, {"ma_quan": "Quán ABC"}):
            printed = self.assert_refused("phải là mã", meal=changed)
            self.assertNotIn(next(iter(changed.values())), printed)

    def test_an_ordinary_note_passes_with_a_reminder(self):
        self.write([MEAL | {"ghi_chu": "Tôm tươi, vé 1.200.000 cho hai người"}])
        status, printed = self.run_command()
        self.assertEqual(status, 0)
        self.assertIn("không để tên người", printed)

    def test_other_columns_are_refused(self):
        for extra, message in (("di_ung", "dị ứng"), ("Sức khỏe", "sức khỏe"), ("ho_ten", "lạ")):
            with self.subTest(extra):
                self.write()
                path = self.folder / MEALS
                header, line = path.read_text("utf-8").splitlines()
                path.write_text(f"{header},{extra}\n{line},x\n", encoding="utf-8")
                status, printed = self.run_command()
                self.assertEqual(status, 1)
                self.assertIn(message, printed)

    def test_a_missing_column_is_named(self):
        self.write()
        (self.folder / DISHES).write_text("ma_bua,mon\n", encoding="utf-8")
        status, printed = self.run_command()
        self.assertEqual(status, 1)
        self.assertIn("thiếu cột: dang_hang", printed)

    def test_files_saved_by_a_spreadsheet(self):
        self.write(delimiter=";")
        path = self.folder / MEALS
        path.write_text(path.read_text("utf-8"), encoding="utf-8-sig")
        self.assertEqual(self.run_command()[0], 0)
        path.write_bytes("ma_bua,quán\n".encode("cp1258", "replace") + b"\xff\n")
        self.assertIn("CSV UTF-8", self.run_command()[1])

    def test_no_figures_from_bad_data(self):
        self.write([MEAL | {"tap": ""}])
        status, printed = self.run_command("metrics")
        self.assertEqual(status, 1)
        self.assertNotIn("BỮA KIỂM", printed)


class Weights(FieldTest):
    def test_empty_files_give_no_figure(self):
        self.write([], [])
        status, printed = self.run_command("metrics")
        self.assertEqual(status, 0)
        self.assertEqual(printed.count("NOT MEASURABLE"), 8)
        self.assertIn("chờ PO duyệt", printed)

    def test_portion_needs_three_weighings(self):
        start = "Khối lượng một phần, tom-su, quán Q1"
        self.assertIn("1 lần cân (có 2/3)", self.one(start, [MEAL], [DISH] * 2))
        app = field._known_dish(DISH).portion_g
        self.assertIn(
            f"đo 50 g, app {app} g, app lệch {app / 50 - 1:+.0%}",
            self.one(start, [MEAL], [DISH] * 3),
        )

    def test_portion_over_restaurants_needs_five(self):
        start = "Khối lượng một phần, tom-su, nhiều quán"
        four, five = meals(4), meals(5)
        self.assertIn("(có 4/5)", self.one(start, four, one_dish_each(four) * 3))
        self.assertIn("(5 quán)", self.one(start, five, one_dish_each(five) * 3))

    def test_only_raw_weighed_and_counted_portions_enter(self):
        for changed in (
            {"khoi_luong_cach": "uoc_luong"},
            {"so_phan_cach": "uoc_luong"},
            {"can_luc": "sau_nau"},
            {"can_luc": ""},
            {"mon": "món lạ"},
        ):
            with self.subTest(changed):
                found = self.findings([MEAL], [DISH | changed] * 3)
                self.assertIn("NOT MEASURABLE", found[0])

    def test_the_dish_name_works_like_its_code(self):
        name = field._known_dish(DISH).name.upper()
        self.assertIn("tom-su", self.findings([MEAL], [DISH | {"mon": name}] * 3)[0])

    def test_edible_share(self):
        start = "Tỷ lệ ăn được"
        self.assertIn("(có 2/3)", self.one(start, [MEAL], [DISH] * 2))
        self.assertIn("đo 0.5, app 0.45", self.one(start, [MEAL], [DISH] * 3))
        cooked = DISH | {"can_luc": "sau_nau", "bo_di_can_luc": "sau_nau"}
        self.assertIn("không so với app", self.one(start, [MEAL], [cooked] * 3))
        self.assertIn("đo 1,", self.one(start, [MEAL], [DISH | {"bo_di_g": "0"}] * 3))

    def test_edible_share_needs_the_same_basis_and_an_empty_plate(self):
        for changed in (
            {"bo_di_can_luc": "sau_nau"},
            {"bo_di_cach": "uoc_luong"},
            {"bo_di_g": "", "bo_di_cach": ""},
            {"an_het": "khong"},
            {"an_het": ""},
            {"dang_hang": "khong_ro"},
        ):
            with self.subTest(changed):
                found = self.one("Tỷ lệ ăn được", [MEAL], [DISH | changed] * 3)
                self.assertIn("NOT MEASURABLE", found)

    def test_forms_are_not_mixed(self):
        rows = [DISH, DISH, DISH | {"dang_hang": "uop_da"}]
        found = [f for f in self.findings([MEAL], rows) if f.startswith("Tỷ lệ")]
        self.assertEqual(len(found), 2)
        self.assertTrue(all("NOT MEASURABLE" in f for f in found))


class Range(FieldTest):
    START = "Khoảng dự báo"

    def test_needs_ten_complete_meals(self):
        nine, ten = meals(9), meals(10)
        self.assertIn("(có 9/10)", self.one(self.START, nine, one_dish_each(nine)))
        self.assertIn("10/10 bữa", self.one(self.START, ten, one_dish_each(ten)))

    def test_where_the_value_falls(self):
        rows = meals(10)
        dishes = one_dish_each(rows)
        dishes[0]["khoi_luong_g"] = "300"  # exactly the upper end
        dishes[1]["khoi_luong_g"] = "301"
        dishes[2] |= {"khoi_luong_g": "99", "bo_di_g": "10"}
        self.assertIn("8/10 bữa; thấp hơn khoảng 1, cao hơn 1", self.one(self.START, rows, dishes))

    def test_a_meal_with_anything_missing_is_left_out(self):
        rows = meals(10)
        for changed in (
            {"khoi_luong_cach": "uoc_luong"},
            {"can_luc": "sau_nau"},
            {"gia_moi_kg": ""},
            {"an_het": "khong"},
        ):
            with self.subTest(changed):
                dishes = [*one_dish_each(rows), DISH | changed]
                self.assertIn("(có 9/10)", self.one(self.START, rows, dishes))
        for changed in ({"ghi_du_mon": ""}, {"ghi_truoc_khi_an": "khong"}, {"app_cao": ""}):
            with self.subTest(changed):
                found = self.one(self.START, [rows[0] | changed, *rows[1:]], one_dish_each(rows))
                self.assertIn("(có 9/10)", found)
        self.assertIn("(có 9/10)", self.one(self.START, rows, one_dish_each(rows[1:])))

    def test_the_value_sums_every_dish(self):
        cooked = DISH | {"dang_hang": "hap_san", "can_luc": "sau_nau", "gia_moi_kg": "500000"}
        self.assertEqual(field.true_value([DISH, cooked]), 300_000)
        self.assertIsNone(field.true_value([]))


class Verdict(FieldTest):
    START = "Kết luận của app"

    def test_needs_twenty_meals_three_people_five_restaurants(self):
        self.assertIn("1 bữa so được (có 19/20)", self.one(self.START, meals(19)))
        self.assertIn("khớp 20/20", self.one(self.START, meals(20)))
        two = [m | {"nguoi_an": f"N{i % 2 + 1}"} for i, m in enumerate(meals(20))]
        self.assertIn("1 người (có 2/3)", self.one(self.START, two))
        four = [m | {"ma_quan": f"Q{i % 4 + 1}"} for i, m in enumerate(meals(20))]
        self.assertIn("1 quán (có 4/5)", self.one(self.START, four))

    def test_agreement_baseline_and_false_positives(self):
        rows = meals(20)
        for row in rows[:6]:
            row |= {"dang_tien": "2"}  # the app says worth it, the person does not
        for row in rows[6:9]:
            row |= {"dang_tien": "1", "ket_luan_app": "nghieng_khong"}
        rows[9]["ket_luan_app"] = "khong"  # the person liked it
        rows[10]["da_xem_ket_luan"] = "co"
        found = self.one(self.START, rows)
        self.assertIn("khớp 13/20 (65%)", found)
        self.assertIn("khớp 11/20 (55%), app hơn", found)
        self.assertIn("chấm 1-2: 6/16", found)
        self.assertIn("trước khi chấm: khớp 12/19", found)

    def test_an_app_no_better_than_always_yes_is_told_so(self):
        self.assertIn("app KHÔNG hơn", self.one(self.START, meals(20)))

    def test_meals_that_cannot_be_compared_do_not_count(self):
        for changed in (
            {"dang_tien": "3"},
            {"dang_tien": ""},
            {"ket_luan_app": "chua_du"},
            {"ket_luan_app": ""},
            {"ghi_truoc_khi_an": ""},
        ):
            with self.subTest(changed):
                first, *rest = meals(20)
                self.assertIn("(có 19/20)", self.one(self.START, [first | changed, *rest]))

    def test_calibration_meals_never_enter_the_test_figures(self):
        rows = meals(20)
        rows[0]["tap"] = "chinh"
        self.assertIn("(có 19/20)", self.one(self.START, rows))
        self.assertIn("(có 1/20)", self.one(self.START, rows, chosen="chinh"))
        weighed = one_dish_each(rows[:1]) * 3
        self.assertIn("NOT MEASURABLE", self.findings(rows, weighed)[0])
        self.assertIn("đo 50 g", self.findings(rows, weighed, chosen="chinh")[0])


if __name__ == "__main__":
    unittest.main()
