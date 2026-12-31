"""One company is one owner (D-81), and one product gives its newest reading only (D-83)."""

from __future__ import annotations

import contextlib
import unittest
from dataclasses import replace
from random import Random
from unittest import mock

from smart_buffet.modules.price_ledger import identity, price_releases
from smart_buffet.modules.price_ledger.identity import Readings, tax_codes
from smart_buffet.modules.price_ledger.ledger_backup import back_up, restore
from smart_buffet.modules.price_ledger.ledger_quality import leaks, quality_report
from smart_buffet.modules.price_ledger.models import (
    OLDER_RULES,
    UNKNOWN,
    Exclusion,
    OwnerBasis,
    ReadMethod,
    ReadStatus,
    ReleaseAction,
    Role,
    Source,
    Verdict,
    role_by_hash,
)
from smart_buffet.modules.price_ledger.price_import import PriceImporter
from smart_buffet.shared.errors import ConflictError, ValidationError
from tests.test_price_ledger import SHRIMP, TODAY, batch, check, seen
from tests.test_release_policy import SHOPS, STRICT, PolicyCase

CODE = "MST 0123456787"
DAY_1, DAY_2, DAY_3 = "2026-12-20", "2026-12-23", "2026-12-26"


class OneCompanyTests(PolicyCase):
    def own(self, shop: str, group: str, name: str = "", evidence: str = "giấy phép") -> None:
        basis = OwnerBasis.TAX_CODE if evidence == CODE else OwnerBasis.OWNERSHIP_PROOF
        self.releases.join_owner([shop], group, name, evidence, "PO", basis=basis)

    def reported(self) -> None:
        """The sequence of the review of 6804a01, up to its last step."""
        self.add(*(seen(s, s, p) for s, p in zip(SHOPS, (300_000, 400_000, 700_000), strict=True)))
        self.approve(*SHOPS)
        self.own("shop-a", "old", "Company X", CODE)
        self.own("shop-a", "aa", "Company A")
        self.own("shop-b", "bb", "Company X", CODE)

    def past_the_program(self) -> None:
        """The last step, as a ledger could hold it already."""
        with mock.patch.object(price_releases, "_same_owner", return_value=[]):
            self.own("shop-c", "old")

    def test_an_owner_nobody_uses_any_more_does_not_come_back_beside_its_twin(self) -> None:
        self.reported()
        with self.assertRaisesRegex(ConflictError, "bb"):
            self.own("shop-c", "old")
        self.assertEqual("shop-c", self.ledger.state().owner_of("shop-c").id)
        self.own("shop-c", "bb")  # the identifier that is in use
        self.assertIsNone(self.price(STRICT))

    def test_what_is_on_record_already_counts_as_one(self) -> None:
        self.reported()
        self.past_the_program()
        price = self.releases.compute(STRICT).prices[0]
        self.assertEqual((None, 2, 2), (price.price_per_kg, price.groups, price.confirmed_groups))
        release = self.releases.build(STRICT, "PO")
        for action in (ReleaseAction.APPROVE, ReleaseAction.PUBLISH):
            with self.assertRaisesRegex(ConflictError, "BLOCKED"):
                self.releases.decide(release.id, action, "x", "PO")
        with self.assertRaisesRegex(ConflictError, "BLOCKED"):
            self.releases.lock(release.id, '{"WAPE": 1}', "PO")
        found = quality_report(self.ledger, STRICT)
        self.assertEqual((2, 0), (found.owners_verified, found.specs_priced))
        self.assertEqual(["bb, old"], found.same_owner)
        self.assertNotIn("0123456787", str(found))

    def test_a_published_release_ends_when_two_owners_are_one(self) -> None:
        for restored in (False, True):
            with self.subTest(restored=restored):
                self.setUp()
                self.reported()
                self.own("shop-c", "cc")
                name = self.publish()
                self.assertEqual(name, self.releases.active().release_id)
                self.past_the_program()
                if restored:
                    copy = back_up(self.path, self.folder / "copies").path
                    restore(copy, self.path, replace=True, safety_folder=self.folder / "copies")
                found = self.releases.active()
                self.assertEqual((None, name), (found.release_id, found.published))
                self.assertIn("không còn đủ 3 chủ", " ".join(found.problems))

    def test_both_shops_of_one_company_move_to_one_new_identifier(self) -> None:
        self.reported()
        self.past_the_program()
        self.releases.join_owner(
            ["shop-b", "shop-c"], "xx", "Company X", CODE, "PO", basis=OwnerBasis.TAX_CODE
        )
        self.assertEqual([], quality_report(self.ledger, STRICT).same_owner)
        self.assertEqual("xx", self.ledger.state().owner_of("shop-c").id)

    def test_an_owner_is_known_by_everything_on_its_record(self) -> None:
        """Each new step gives only a part of what the owner in use is known by."""
        for name, evidence in (("Company X", "giấy phép"), ("", CODE), ("công ty: x.", CODE)):
            with self.subTest(name=name, evidence=evidence):
                self.setUp()
                self.reported()
                with self.assertRaises(ConflictError):
                    self.own("shop-c", "cc", name, evidence)
        self.setUp()
        self.reported()
        with self.assertRaisesRegex(ConflictError, "bb"):  # the code, given as an identifier
            self.own("shop-c", "mst-0123456787")

    def test_an_owner_is_known_by_the_sites_it_still_has(self) -> None:
        twin = Source("twin", "twin", "www.shop-a.example")
        self.add(seen("a"), sources=(*(Source(s, s, f"{s}.example") for s in SHOPS), twin))
        with mock.patch.object(price_releases, "_same_owner", return_value=[]):
            self.own("shop-a", "o1")
            self.own("twin", "o2")
        with self.assertRaisesRegex(ConflictError, "o1"):
            self.own("shop-b", "o2")
        state = self.ledger.state()
        self.assertEqual(state.company_of("shop-a"), state.company_of("twin"))

    def test_owners_joined_through_a_third_are_one(self) -> None:
        self.add(*(seen(s, s) for s in SHOPS))
        with mock.patch.object(price_releases, "_same_owner", return_value=[]):
            self.own("shop-a", "o1", "Company X")
            self.own("shop-b", "o2", "Company X", CODE)
            self.own("shop-c", "o3", "Company Z", CODE)
        state = self.ledger.state()
        self.assertEqual({"o1"}, {state.company_of(shop).id for shop in SHOPS})

    def linked_by_a_record_nobody_uses(self) -> None:
        self.add(
            *(seen(s, s, p) for s, p in zip(SHOPS, (300_000, 400_000, 700_000), strict=True)),
            shops=(*SHOPS, "shop-d"),
        )
        self.approve(*SHOPS)
        self.own("shop-d", "o3", "Company X", CODE)
        self.own("shop-d", "dd", "Company D")
        self.own("shop-a", "o1", "Company X")

    def test_a_record_nobody_uses_still_says_who_is_one(self) -> None:
        self.linked_by_a_record_nobody_uses()
        with self.assertRaisesRegex(ConflictError, "o1"):
            self.own("shop-b", "o2", "", CODE)
        with mock.patch.object(price_releases, "_same_owner", return_value=[]):
            self.own("shop-b", "o2", "", CODE)
        self.own("shop-c", "cc", "Company C")
        self.assertEqual((None, 2), (self.price(STRICT), self.groups()))
        self.assertEqual(["o1, o2"], quality_report(self.ledger, STRICT).same_owner)

    def groups(self) -> int:
        return self.releases.compute(STRICT).prices[0].groups

    def test_a_record_written_again_correctly_no_longer_does(self) -> None:
        """The way out of a wrong code: the same company, recorded once more."""
        self.add(*(seen(s, s) for s in SHOPS))
        self.approve(*SHOPS)
        self.own("shop-a", "wrong", "Company A", CODE)  # the code of company X
        self.own("shop-a", "vague", "Company A")  # says less, so it corrects nothing
        with self.assertRaisesRegex(ConflictError, "vague"):
            self.own("shop-b", "bb", "Company X", CODE)
        self.own("shop-a", "wrong")
        self.own("shop-a", "right", "Company A", "MST 0312345602")
        self.own("shop-b", "bb", "Company X", CODE)
        self.own("shop-c", "cc", "Company C")
        self.assertEqual(3, self.groups())
        self.assertEqual([], quality_report(self.ledger, STRICT).same_owner)

    def test_a_shop_does_not_leave_its_company_without_a_name(self) -> None:
        self.add(*(seen(s, s) for s in SHOPS))
        self.approve(*SHOPS)
        self.releases.join_owner(SHOPS, "o1", "Company X", CODE, "PO", basis=OwnerBasis.TAX_CODE)
        with self.assertRaisesRegex(ConflictError, "tên pháp nhân hoặc mã số thuế"):
            self.own("shop-b", "o2")
        self.own("shop-b", "o2", "Company B")
        self.assertEqual(2, self.groups())

    def three_shops_of_one_company(self) -> None:
        prices = zip(SHOPS, (300_000, 400_000, 700_000), strict=True)
        self.add(*(seen(s, s, p) for s, p in prices), shops=(*SHOPS, "shop-d", "shop-e"))
        self.approve(*SHOPS)
        self.releases.join_owner(SHOPS, "o1", "Company X", CODE, "PO", basis=OwnerBasis.TAX_CODE)

    def test_nor_by_taking_another_shop_along(self) -> None:
        def together(first: str, second: str, group: str) -> None:
            self.releases.join_owner([first, second], group, "", "giấy phép", "PO")

        def one_by_one(first: str, second: str, group: str) -> None:
            self.own(second, group)
            self.own(first, group)

        for move in (together, one_by_one):
            with self.subTest(move.__name__):
                self.setUp()
                self.three_shops_of_one_company()
                move("shop-b", "shop-d", "o2")
                move("shop-c", "shop-e", "o3")
                self.assertEqual((None, 1), (self.price(STRICT), self.groups()))
                self.assertEqual(["o1, o2, o3"], quality_report(self.ledger, STRICT).same_owner)
                self.own("shop-b", "o4", "Company B")  # the way out
                self.assertEqual(2, self.groups())

    def test_nor_when_the_company_is_written_again(self) -> None:
        self.three_shops_of_one_company()
        self.releases.join_owner(["shop-b", "shop-d"], "u1", "", "giấy phép", "PO")
        self.releases.join_owner(["shop-a", "shop-c"], "o2", "Company X", CODE, "PO")
        self.releases.join_owner(["shop-c", "shop-e"], "u2", "", "giấy phép", "PO")
        self.own("shop-a", "o3", "Company X", CODE)
        self.assertEqual((None, 1), (self.price(STRICT), self.groups()))

    def test_a_link_lost_by_writing_again_is_told(self) -> None:
        """Company X loses its name in the new record, and then stands under that name as well."""
        for codes in ((CODE,), (CODE, "MST 0312345602")):  # once, and twice
            with self.subTest(codes):
                self.setUp()
                self.three_shops_of_one_company()
                self.own("shop-c", "cc", "Company C")
                self.releases.join_owner(["shop-b", "shop-d"], "u", "", "giấy phép", "PO")
                for number, code in enumerate(codes):
                    self.own("shop-a", f"x{number}", "CTY X", code)
                self.assertNotIn("once_one_owner", quality_report(self.ledger, STRICT).issues)
                self.own("shop-b", "y", "Company X")
                found = quality_report(self.ledger, STRICT)
                self.assertEqual(1, found.issues["once_one_owner"])
                last = f"x{len(codes) - 1}, y"
                self.assertIn(last, found.examples["once_one_owner"][0].message)
                self.assertNotIn("0123456787", str(found))

    def test_nor_is_it_missed_when_the_new_record_is_left_too(self) -> None:
        self.three_shops_of_one_company()
        self.own("shop-c", "cc", "Company C")
        self.releases.join_owner(["shop-b", "shop-d"], "u", "", "giấy phép", "PO")
        self.own("shop-a", "x1", "CTY X", CODE)
        self.own("shop-a", "u")
        self.own("shop-b", "x2", "Company X")
        self.assertEqual(1, quality_report(self.ledger, STRICT).issues["once_one_owner"])

    def test_no_order_of_moves_splits_a_company_nobody_else_was_named_for(self) -> None:
        """Every record is unnamed or company X, with the right code or another one."""
        random = Random(29)
        records = ("", "giấy phép"), ("Company X", CODE)
        shops = (*SHOPS, "shop-d", "shop-e")
        for case in range(60):
            self.setUp()
            self.three_shops_of_one_company()
            moves = []
            for step in range(8):
                moved = random.sample(shops, random.randint(1, 2))
                group = f"g{random.randint(max(0, step - 2), step)}"  # a new one, or a late one
                name, evidence = random.choice(records)
                moves.append((moved, group, name, evidence))
                with contextlib.suppress(ConflictError):
                    self.releases.join_owner(moved, group, name, evidence, "PO")
            state = self.ledger.state()
            with self.subTest(case=case, moves=moves):
                self.assertEqual(1, len({state.company_of(shop).id for shop in SHOPS}))

    def test_a_name_that_says_nothing_is_no_name(self) -> None:
        self.three_shops_of_one_company()
        for name in ("-", ".", "???", "N/A", "chưa biết", "Không rõ!", " o2 "):
            with self.subTest(name), self.assertRaisesRegex(ConflictError, "tên pháp nhân"):
                self.own("shop-b", "o2", name)

    def test_a_twin_does_not_leave_its_company_without_a_name(self) -> None:
        self.reported()
        self.past_the_program()  # b and c are Company X under two identifiers
        self.own("shop-c", "o3")
        self.assertEqual((None, 2), (self.price(STRICT), self.groups()))

    def test_a_mistaken_join_is_undone_by_naming_the_owners(self) -> None:
        for back in (("aa", "bb"), ("a2", "b2")):
            with self.subTest(back):
                self.setUp()
                self.add(*(seen(s, s) for s in SHOPS))
                for shop, group in zip(SHOPS, ("aa", "bb", "cc"), strict=True):
                    self.own(shop, group, f"Company {group[0]}")
                self.approve(*SHOPS)
                self.releases.join_owner(SHOPS[:2], "m", "", "giấy phép", "PO")
                self.assertEqual(2, self.groups())
                self.own("shop-a", back[0], "Company a")
                self.own("shop-b", back[1], "Company b")
                self.assertEqual(3, self.groups())

    def test_a_wrong_code_is_undone_though_another_shop_left_before(self) -> None:
        self.add(seen("a"), shops=(*SHOPS, "shop-d"))
        both = ["shop-a", "shop-d"]
        self.releases.join_owner(both, "w", "Company X", CODE, "PO", basis=OwnerBasis.TAX_CODE)
        self.own("shop-d", "dd", "Company D")
        self.own("shop-a", "r", "Company X", "MST 0312345602")
        self.own("shop-b", "yy", "Company Y", CODE)  # whose code it really is
        self.assertEqual([], self.ledger.state().same_owner)

    def test_a_record_written_again_is_not_used_any_more(self) -> None:
        self.three_shops_of_one_company()
        with mock.patch.object(price_releases, "_same_owner", return_value=[]):
            self.own("shop-d", "w", "Company X", CODE)
            self.own("shop-d", "r", "Company X", "MST 0312345602")
            with self.assertRaisesRegex(ConflictError, "ghi lại"):
                self.own("shop-d", "w")
            self.own("shop-d", "dd", "Company D")
        state = self.ledger.state()
        self.assertIn("w", state.outdated_owners)
        past = replace(state, owners={**state.owners, "shop-d": ("w", "r", "w", "dd")})
        self.assertNotIn("w", past.outdated_owners)  # said again, past the program

    def test_numbers_as_people_write_them(self) -> None:
        self.add(seen("a"))
        for number in (
            "012,345,678,901",
            "012—345—678—901",
            "012\u2010345\u2010678\u2010901",
            "012·345·678·901",
            "012:345:678:901",
            "(012)345678901",
            "0123 4567 8901 2021",
            "0123 4567 8901",
            "012345 678901",
            "012 345678901",
            "012/345/678/901",
            "012_345_678_901",
            "012 345 678 901 29/12/2026",
        ):
            with self.subTest(number), self.assertRaisesRegex(ValidationError, "cá nhân"):
                self.own("shop-a", "o", "", f"CCCD {number}")
        for text in ("năm 2024, 2025, 2026", "300,000; 350,000"):
            self.own("shop-a", text, "", text)
        for text in ("MST 0123 456 787 29/12/2026", "0123\u200b456787", "ngày 29.12, 0123.456.787"):
            with self.subTest(text):
                self.assertEqual({"0123456787"}, set(tax_codes(text)))

    def test_importing_again_changes_nothing(self) -> None:
        self.reported()
        self.past_the_program()
        self.add(*(seen(s, s, p) for s, p in zip(SHOPS, (300_000, 400_000, 700_000), strict=True)))
        self.assertEqual(2, self.releases.compute(STRICT).prices[0].groups)

    def test_one_company_on_both_sides_is_a_leak(self) -> None:
        hidden, shown = (
            next(n for n in map("n-{}".format, range(40)) if role_by_hash(n, 0.3) is role)
            for role in (Role.VERIFICATION, Role.CALIBRATION)
        )
        new = {
            "shops": (),
            "sources": tuple(Source(n, n, f"{n}.example") for n in (hidden, shown)),
            "legacy_roles": False,
            "verification_share": 0.3,
        }
        self.add(**new)
        self.add(*(seen(n, n) for n in (hidden, shown)), **new)
        with mock.patch.object(price_releases, "_same_owner", return_value=[]):
            self.own(shown, "o1", "Company X", CODE)
            self.assertEqual([], leaks(self.ledger.state()))
            self.own(hidden, "o2", "Company Y", CODE)
        found = leaks(self.ledger.state())
        self.assertEqual(1, len(found))
        self.assertNotIn("0123456787", found[0])
        self.own(hidden, "o3", "Company Z")  # who owns it did not change, only what is written
        self.assertEqual(1, len(leaks(self.ledger.state())))


class NewestReadingTests(PolicyCase):
    """Two owners give 400,000 and 600,000; shop-a is read more than once."""

    def setUp(self) -> None:
        super().setUp()
        self.importer = PriceImporter(self.ledger, lambda: self.today)
        rows = [seen("b", "shop-b", 400_000), seen("c", "shop-c", 600_000)]
        self.add(*rows)
        for shop in SHOPS:
            self.releases.join_owner([shop], f"owner-{shop}", "", "giấy phép", "PO")
        self.approve(*SHOPS)

    def read(self, name: str, price: float | None, day: str, **changes) -> None:
        """One product of shop-a, unless `changes` say otherwise."""
        same = {"product_name": "Tôm sú", "source_url": "https://shop-a.example/tom"}
        self.add(seen(name, "shop-a", price, **{"observed_date": day, **same, **changes}), shops=())

    def counted(self, rules=STRICT) -> set[str]:
        lines = self.releases.trace("S1", rules).lines
        return {line.observation.id for line in lines if line.counted} - {"b", "c"}

    def why(self, name: str) -> tuple[str, ...]:
        lines = self.releases.trace("S1", STRICT).lines
        return next(line.reasons for line in lines if line.observation.id == name)

    def test_only_the_newest_counts_and_all_are_kept(self) -> None:
        self.read("a3", 300_000, DAY_3)
        self.read("a1", 100_000, DAY_1)  # recorded later, seen earlier
        self.read("a2", 200_000, DAY_2)
        self.assertEqual({"a3"}, self.counted())
        self.assertEqual((Exclusion.OUTDATED.value,), self.why("a1"))
        self.assertEqual(400_000, self.price(STRICT))
        self.assertEqual(3, self.releases.compute(STRICT).prices[0].observations)
        self.assertEqual(5, len(list(self.ledger.observations())))
        found = quality_report(self.ledger, STRICT)
        self.assertEqual((3, 3), (found.passing, found.passing_if_settled))

    def test_an_older_price_does_not_come_back(self) -> None:
        unread = {
            "status": ReadStatus.PAGE_GONE,
            "read_method": ReadMethod.NOT_READ,
            "price_quote": "",
        }
        for case, price, changes in (
            ("promo", 200_000, {"promo": True}),
            ("no price", None, {}),
            ("page gone", None, {**unread, "product_name": ""}),
            ("no unit", 200_000, {"unit_explicit": False}),
            ("form", 200_000, {"form": "unspecified"}),
            ("size", 200_000, {"size_low": None, "size_high": None, "size_unit": ""}),
            ("other kind", 200_000, {"matches_spec": False}),
            ("wholesale", 200_000, {"price_type": "wholesale"}),
            ("specification", 200_000, {"spec_id": None}),
            ("name", 200_000, {"product_name": " "}),
        ):
            with self.subTest(case):
                self.setUp()
                self.read("a1", 300_000, DAY_1)
                self.assertEqual({"a1"}, self.counted())
                self.read("a2", price, DAY_2, **changes)
                self.assertEqual(set(), self.counted())
                self.assertIsNone(self.price(STRICT))
                self.assertEqual(2, quality_report(self.ledger, STRICT).passing)

    def test_nor_when_the_newest_is_withdrawn_or_found_wrong(self) -> None:
        for how in ("withdrawn", "mismatch"):
            with self.subTest(how):
                self.setUp()
                self.read("a1", 300_000, DAY_1)
                self.read("a2", 200_000, DAY_2)
                if how == "withdrawn":
                    self.importer.correct("a2", None, "đọc nhầm", "PO")
                else:
                    self.releases.review("a2", Verdict.MISMATCH, "khác", "PO")
                self.assertEqual(set(), self.counted())
                self.read("a3", 250_000, DAY_3)  # the way back
                self.assertEqual({"a3"}, self.counted())

    def test_a_replacement_speaks_for_what_it_replaces(self) -> None:
        same = {"product_name": "Tôm sú", "source_url": "https://shop-a.example/tom"}
        self.read("a1", 300_000, DAY_1)
        self.read("typo", 200_000, DAY_3)
        self.read("typo-again", 200_000, DAY_3)  # the same record twice
        right = seen("a2", "shop-a", 200_000, observed_date=DAY_2, **same)
        self.importer.correct("typo", right, "sai ngày", "PO")
        self.assertEqual({"a2"}, self.counted())
        other = seen("else", "shop-a", 200_000, observed_date=DAY_2, product_name="Tôm khác")
        self.importer.correct("a2", other, "sản phẩm khác", "PO")
        self.assertEqual({"a1", "else"}, self.counted())

    def test_two_readings_of_one_day_that_agree_count_once(self) -> None:
        self.read("a1", 300_000, DAY_1)
        self.read("a2", 300_000, DAY_1, quantity=1000, unit="g", comment="lần hai")
        self.read("a3", 300_000, DAY_1, species=UNKNOWN)
        self.assertEqual({"a1"}, self.counted())
        self.assertEqual((Exclusion.DUPLICATE.value,), self.why("a2"))
        self.assertEqual(3, quality_report(self.ledger, STRICT).passing)

    def test_two_readings_of_one_day_that_disagree_give_no_price(self) -> None:
        for price, changes in (
            (350_000, {}),
            (300_000, {"promo": True}),
            (300_000, {"price_type": "wholesale"}),
            (350_000, {"unit_explicit": False, "unit": ""}),
            (350_000, {"product_name": ""}),
        ):
            with self.subTest(price=price, changes=changes):
                self.setUp()
                self.read("a0", 100_000, DAY_1)
                self.read("a1", 300_000, DAY_2)
                self.read("a2", price, DAY_2, **changes)
                self.assertEqual(set(), self.counted())
                self.assertIn(Exclusion.DISPUTED.value, self.why("a1"))
                self.importer.correct("a2", None, "đọc nhầm", "PO")
                self.assertEqual({"a1"}, self.counted())

    def test_a_page_that_did_not_load_at_first_disputes_nothing(self) -> None:
        self.read("a1", 300_000, DAY_2)
        blocked = {"status": ReadStatus.BLOCKED, "read_method": ReadMethod.NOT_READ}
        self.read("a2", None, DAY_2, price_quote="", product_name="", **blocked)
        self.assertEqual({"a1"}, self.counted())

    def test_a_price_without_a_name_is_no_known_product(self) -> None:
        self.read("a1", 300_000, DAY_1, product_name="  ")
        self.assertEqual((Exclusion.UNNAMED.value,), self.why("a1"))
        self.assertIsNone(self.price(STRICT))

    def test_one_product_written_differently(self) -> None:
        for changes in (
            {"product_name": " TÔM  sú "},
            {"source_url": "http://www.shop-a.example/tom/"},
            {"source_url": "https://SHOP-A.example/tom?UTM_source=x&fbclid=1&_pos=2#mo-ta"},
            {"size_low": 1000 / 28, "size_high": 1000 / 24, "size_unit": "g_each"},
            {"area": ""},
        ):
            with self.subTest(changes):
                self.setUp()
                self.read("a1", 300_000, DAY_1)
                self.read("a2", 310_000, DAY_2, **changes)
                self.assertNotIn("a1", self.counted())

    def test_different_products_stay_apart(self) -> None:
        for changes in (
            {"product_name": "Tôm sú loại lớn"},
            {"source_url": "https://shop-a.example/tom?id=2"},
            {"source_url": "https://shop-a.example/tom-2"},
            {"size_low": 28, "size_high": 32},
            {"quantity": 500, "unit": "g"},
            {"area": "Đà Nẵng"},
            {"grade": "loại 1"},
            {"piece_g_low": 40, "piece_g_high": 42},
        ):
            for day in (DAY_1, DAY_2):
                with self.subTest(changes, day=day):
                    self.setUp()
                    said = {"grade": "loại 2", "piece_g_low": 30, "piece_g_high": 32}
                    self.read("a1", 300_000, DAY_1, **said)
                    self.read("a2", 310_000, day, **{**said, **changes})
                    self.assertEqual({"a1", "a2"}, self.counted())
                    issues = quality_report(self.ledger, STRICT).issues
                    same_page = "tom-2" not in str(changes) and "id=2" not in str(changes)
                    self.assertEqual(day != DAY_1 and same_page, "same_page" in issues)

    def test_another_specification_is_another_product(self) -> None:
        other = replace(SHRIMP, id="S2", label="khác")
        self.read("a1", 300_000, DAY_1)
        row = seen("a2", spec_id="S2", product_name="Tôm sú", observed_date=DAY_2)
        row = replace(row, source_url="https://shop-a.example/tom")
        self.add(row, shops=(), specs=(SHRIMP, other))
        self.assertEqual({"a1"}, self.counted())

    def test_another_shop_is_another_product(self) -> None:
        self.read("a1", 300_000, DAY_1)
        same = {"product_name": "Tôm sú", "source_url": "https://shop-b.example/tom"}
        self.add(seen("b2", "shop-b", 400_000, observed_date=DAY_2, **same), shops=())
        self.assertEqual({"a1", "b2"}, self.counted())

    def test_a_newer_reading_ends_the_release(self) -> None:
        for spec in ("S1", None):
            with self.subTest(spec):
                self.setUp()
                self.read("a1", 300_000, DAY_1)
                name = self.publish()
                draft = self.releases.build(replace(STRICT, min_groups=3, max_age_days=13), "PO").id
                self.read("other", 900_000, DAY_2, product_name="Tôm khác")
                self.assertEqual(name, self.releases.active().release_id)
                self.read("a2", 300_000, DAY_2, spec_id=spec)
                found = self.releases.active()
                self.assertEqual((None, name), (found.release_id, found.published))
                self.assertIn("a1", " ".join(found.problems))
                self.assertIn("lần đọc", " ".join(self.releases.blockers(draft)))
                with self.assertRaisesRegex(ConflictError, "lần đọc"):
                    self.releases.decide(draft, ReleaseAction.APPROVE, "x", "PO")

    def test_a_day_in_the_past_does_not_hide_the_newer_reading(self) -> None:
        self.read("a1", 300_000, DAY_1)
        self.add(
            seen("b0", "shop-b", 400_000, observed_date=DAY_1),
            seen("c0", "shop-c", 600_000, observed_date=DAY_1),
            shops=(),
        )
        self.read("a2", 200_000, DAY_2, promo=True)
        past = replace(STRICT, as_of=DAY_1)
        self.assertEqual({"a1", "b0", "c0"}, self.counted(past))  # what was known that day
        release = self.releases.build(past, "PO")
        self.assertIn("lần đọc", " ".join(self.releases.blockers(release.id)))

    def test_a_verdict_that_is_taken_back_ends_the_release(self) -> None:
        self.read("a1", 300_000, DAY_1)
        self.read("a2", 350_000, DAY_1)
        self.releases.review("a2", Verdict.MISMATCH, "khác", "PO")
        name = self.publish()
        self.assertEqual(name, self.releases.active().release_id)
        self.releases.review("a2", Verdict.MATCH, "nhìn lại thì đúng", "PO")
        self.assertIsNone(self.price(STRICT))
        self.assertIsNone(self.releases.active().release_id)
        self.assertIn("lần đọc", " ".join(self.releases.blockers(name)))

    def test_a_copy_withdrawn_for_itself_is_still_a_newer_reading(self) -> None:
        self.read("a1", 300_000, DAY_1)
        self.read("a2", 200_000, DAY_2)
        self.read("a2b", 200_000, DAY_2, species=UNKNOWN)
        self.importer.correct("a2", None, "đọc nhầm", "PO")
        other = seen("else", "shop-a", 200_000, observed_date=DAY_2, product_name="Tôm khác")
        self.importer.correct("a2b", other, "sản phẩm khác", "PO")
        self.assertEqual({"else"}, self.counted())

    def test_what_says_more_counts_whatever_the_identifiers(self) -> None:
        areas = ("Hà Nội", "", "TP.HCM")
        for names in (("a1", "a2", "a3"), ("a2", "a1", "a3"), ("a3", "a1", "a2")):
            with self.subTest(names):
                self.setUp()
                for name, area in zip(names, areas, strict=True):
                    self.read(name, 300_000, DAY_1, area=area)
                self.assertEqual({names[0], names[2]}, self.counted())
                self.assertEqual(4, quality_report(self.ledger, STRICT).passing)

    def test_nor_does_the_price_hang_on_them_when_all_say_as_much(self) -> None:
        said = (
            {"area": "Hà Nội", "grade": ""},
            {"area": "", "grade": "loại 1"},
            {"area": "TP.HCM", "grade": ""},
        )
        found = set()
        for names in (("a1", "a2", "a3"), ("a2", "a1", "a3"), ("a3", "a2", "a1")):
            self.setUp()
            for name, changes in zip(names, said, strict=True):
                self.read(name, 450_000, DAY_1, **changes)
            self.read("other", 550_000, DAY_1, product_name="Tôm khác")
            ids = self.counted() - {"other"}
            found.add(frozenset(names.index(name) for name in ids))
        self.assertEqual(1, len(found))

    def test_thousands_of_products_under_one_name(self) -> None:
        same = {"product_name": "Tôm", "source_url": "https://shop-a.example/x"}
        rows = [seen(f"r{n}", area=f"khu {n}", **same) for n in range(1500)]
        with mock.patch.object(identity, "_may_be_one", wraps=identity._may_be_one) as compared:
            readings = Readings(rows, {}, lambda name: False)
            self.assertEqual({None}, {readings.against(row) for row in rows})
        self.assertLess(compared.call_count, 5000)

    def test_a_page_read_again_is_told_when_an_old_price_still_counts(self) -> None:
        for changes in (
            {"product_name": "Tôm sú mới", "promo": True},
            {"form": "frozen"},
            {"product_name": "Tôm sú mới", "spec_id": None},
        ):
            with self.subTest(changes):
                self.setUp()
                self.read("a1", 300_000, DAY_1)
                self.assertNotIn("same_page", quality_report(self.ledger, STRICT).issues)
                self.read("a2", 200_000, DAY_2, **changes)
                self.assertEqual({"a1"}, self.counted())
                self.assertIn("same_page", quality_report(self.ledger, STRICT).issues)

    def test_thousands_of_readings_of_one_page(self) -> None:
        """Counted in comparisons, not in seconds: each kind of reading is compared once."""
        rows = [
            seen(
                f"r{n}", product_name="Tôm" if n % 2 else "", source_url="https://shop-a.example/x"
            )
            for n in range(4000)
        ]
        with mock.patch.object(identity, "_may_be_one", wraps=identity._may_be_one) as compared:
            readings = Readings(rows, {}, lambda name: False)
            for row in rows:
                readings.against(row)
        self.assertLess(compared.call_count, 10)

    def test_history_is_worked_out_as_it_was(self) -> None:
        self.read("a1", 300_000, DAY_1)
        before = self.releases.build(STRICT, "PO").id
        older = replace(STRICT, version=OLDER_RULES)
        self.read("a2", 200_000, DAY_2)
        self.assertTrue(self.releases.reproduces(before))
        self.assertEqual({"a1", "a2"}, self.counted(older))

    def test_the_verification_set_is_read_the_same_way(self) -> None:
        self.read("a1", 300_000, DAY_1)
        hidden = next(
            n for n in map("n-{}".format, range(40)) if role_by_hash(n, 0.3) is Role.VERIFICATION
        )
        new = {
            "shops": (),
            "sources": (Source(hidden, hidden, f"{hidden}.example"),),
            "checks": (check(hidden),),
            "legacy_roles": False,
            "verification_share": 0.3,
        }
        self.add(**new)
        self.releases.join_owner([hidden], "owner-h", "", "giấy phép", "PO")
        self.approve(hidden)
        product = {"product_name": "Tôm", "source_url": f"https://{hidden}.example/tom"}

        def record(name: str, price: float, day: str = TODAY, **changes) -> None:
            row = seen(name, hidden, price, observed_date=day, **{**product, **changes})
            self.importer.run(batch(row, **{**new, "sources": ()}), "test")

        record("before", 111_000)  # the day of the lock, recorded before it
        lock = self.releases.lock(self.releases.build(STRICT, "PO").id, '{"WAPE": 1}', "PO")
        record("v1", 500_000)
        record("disputed-1", 500_000, product_name="Mực")
        record("disputed-2", 510_000, product_name="Mực")
        record("once", 520_000, product_name="Cua")
        record("twice", 520_000, product_name="Cua", comment="x")
        self.today = "2026-12-30"
        record("v2", 450_000, "2026-12-29", product_name="Cá")
        record("v3", 460_000, "2026-12-30", product_name="Cá")
        record("wrong", 470_000, "2026-12-30", product_name="Bò")
        self.releases.review("wrong", Verdict.MISMATCH, "khác", "PO")
        lines = {line.observation.id: line for line in self.releases.trace("S1", STRICT).lines}
        self.assertNotIn(Exclusion.DISPUTED.value, str(lines.get("disputed-1")))  # no hint
        shown = self.releases.open_verification(lock.id, "x", "PO")
        self.assertEqual({"once", "v3"}, {row.id for row in shown})
        visible = {
            line.observation.id
            for line in self.releases.trace("S1", STRICT).lines
            if line.price_visible
        }
        self.assertEqual({"once", "v3", "a1", "b", "c"}, visible)


if __name__ == "__main__":
    unittest.main()
