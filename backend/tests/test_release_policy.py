"""The owner's release policy (D-80, D-81, D-82), from the draft to what is in force."""

from __future__ import annotations

import json
import sqlite3
import unicodedata
import unittest
from contextlib import closing
from dataclasses import replace
from unittest import mock

from smart_buffet.core.migrations import migrate
from smart_buffet.modules.price_ledger import repository as sqlite_ledger
from smart_buffet.modules.price_ledger.identity import tax_codes
from smart_buffet.modules.price_ledger.ledger_backup import back_up, restore, verify
from smart_buffet.modules.price_ledger.ledger_ports import Changes
from smart_buffet.modules.price_ledger.ledger_quality import quality_report
from smart_buffet.modules.price_ledger.models import (
    OLDER_RULES,
    POLICY,
    RULE_VERSION,
    Exclusion,
    OwnerBasis,
    OwnerGroup,
    OwnerStatus,
    ReleaseAction,
    ReleaseDecision,
    ReleaseKind,
    ReleaseRules,
    RightsBasis,
    RightsDecision,
    RightsScope,
    RightsStatus,
    Role,
    RoleBasis,
    Source,
    TermsFinding,
    Verdict,
    broken_rules,
    role_by_hash,
)
from smart_buffet.modules.price_ledger.price_import import PriceImporter
from smart_buffet.modules.price_ledger.repository import SqlitePriceLedger
from smart_buffet.shared.errors import ConflictError, ValidationError
from tests.test_price_ledger import SHRIMP, TODAY, Desk, LedgerCase, batch, check, seen

STRICT = ReleaseRules(as_of=TODAY, min_groups=3, max_age_days=14)
SHOPS = ("shop-a", "shop-b", "shop-c")
DAY_14, DAY_15 = "2027-01-11", "2027-01-12"


class PolicyCase(LedgerCase):
    def three(self, *prices: float, **changes) -> None:
        """Three verified owners with a price each, and a fourth shop that is approved only."""
        self.add(
            *(seen(s, s, p, **changes) for s, p in zip(SHOPS, prices, strict=True)),
            shops=(*SHOPS, "shop-d"),
        )
        for shop in SHOPS:
            self.releases.join_owner([shop], f"owner-{shop}", "", "giấy phép", "PO")
        self.approve(*SHOPS, "shop-d")

    def add_fourth(self, price: float = 900_000, **changes) -> None:
        self.add(seen("d", "shop-d", price, **changes), shops=(*SHOPS, "shop-d"), checks=())

    def publish(self, rules: ReleaseRules = STRICT) -> str:
        name = self.releases.build(rules, "PO").id
        for action in (ReleaseAction.APPROVE, ReleaseAction.PUBLISH):
            self.releases.decide(name, action, "ổn", "PO")
        return name


class ReportedCases(PolicyCase):
    """The three cases the review reproduced on 8a68e86."""

    def test_promotions_give_no_price(self) -> None:
        self.three(300_000, 400_000, 600_000, promo=True)
        self.assertIsNone(self.price(STRICT))

    def test_a_release_is_out_of_force_on_the_fifteenth_day(self) -> None:
        self.three(300_000, 400_000, 600_000)
        name = self.publish()
        self.today = DAY_14
        self.assertEqual(name, self.releases.active().release_id)
        self.today = DAY_15
        self.assertIsNone(self.releases.active().release_id)

    def test_an_unverified_owner_does_not_move_a_price(self) -> None:
        self.three(300_000, 400_000, 600_000)
        self.assertEqual(400_000, self.price(STRICT))
        self.add_fourth()
        self.assertEqual(400_000, self.price(STRICT))


class PolicyTests(unittest.TestCase):
    def test_the_numbers_the_owner_decided(self) -> None:
        self.assertEqual((7, 14, 3), (POLICY.recheck_days, POLICY.max_age_days, POLICY.min_groups))

    def test_stricter_rules_pass_and_weaker_ones_do_not(self) -> None:
        for rules in (STRICT, replace(STRICT, min_groups=5), replace(STRICT, max_age_days=1)):
            self.assertEqual([], POLICY.broken_by(rules))
        for weaker in (
            {"min_groups": None},
            {"min_groups": 2},
            {"max_age_days": None},
            {"max_age_days": 15},
            {"with_promo": True},
            {"assumed_owners": True},
            {"assumed_findings": ("silent",)},
            {"widest_piece": 2.0},
            {"widest_piece": float("nan")},
            {"rounding": 1_000_000},
            {"version": OLDER_RULES},
        ):
            with self.subTest(weaker):
                self.assertEqual(1, len(POLICY.broken_by(replace(STRICT, **weaker))))

    def test_age_is_counted_from_the_day_the_price_was_seen(self) -> None:
        for day, posted, wanted in (
            ("2026-12-14", "", []),
            ("2026-12-13", "", [Exclusion.EXPIRED]),
            ("2026-12-14", "2026-01-01", []),  # an old notice, seen lately
        ):
            row = seen(observed_date=day, posted_date=posted)
            self.assertEqual(wanted, broken_rules(row, SHRIMP, STRICT))

    def test_only_a_simulation_counts_promotions(self) -> None:
        self.assertEqual([Exclusion.PROMO], broken_rules(seen(promo=True), SHRIMP, STRICT))
        assumed = replace(STRICT, with_promo=True)
        self.assertEqual([], broken_rules(seen(promo=True), SHRIMP, assumed))
        self.assertIs(ReleaseKind.SIMULATION, assumed.kind)
        self.assertIs(ReleaseKind.SIMULATION, replace(STRICT, assumed_owners=True).kind)
        self.assertIs(ReleaseKind.DRAFT, STRICT.kind)

    def test_tax_codes_are_those_of_organisations(self) -> None:
        for text, wanted in {
            "MST 0123456787": {"0123456787"},
            "MST 0123 456 787.": {"0123456787"},
            "MST-0123456787": {"0123456787"},
            "0123-456-787": {"0123456787"},
            "0123\u00a0456  787": {"0123456787"},
            "MST 0123456787 29/12/2026": {"0123456787"},
            "0123456787-001": {"0123456787"},  # a branch belongs to its company
            "0123456787001": {"0123456787"},
            "0123456789": set(),  # a telephone or a typing error: the last digit does not fit
            "012345678701": set(),  # the number of a person
            "điện thoại 01234567": set(),
        }.items():
            with self.subTest(text):
                self.assertEqual(wanted, set(tax_codes(text)))


class LifeOfARelease(PolicyCase):
    def test_weaker_rules_are_stopped_at_every_step(self) -> None:
        self.three(300_000, 400_000, 600_000)
        for weaker in (
            {"min_groups": 1},
            {"max_age_days": 30},
            {"with_promo": True},
            {"assumed_owners": True},
        ):
            with self.subTest(weaker):
                release = self.releases.build(replace(STRICT, **weaker), "PO")
                self.assertEqual(400_000, release.prices[0].price_per_kg)  # it can be looked at
                self.assertNotEqual([], self.releases.blockers(release.id))
                for action in (ReleaseAction.APPROVE, ReleaseAction.PUBLISH):
                    with self.assertRaisesRegex(ConflictError, "BLOCKED"):
                        self.releases.decide(release.id, action, "x", "PO")
                with self.assertRaisesRegex(ConflictError, "BLOCKED"):
                    self.releases.lock(release.id, '{"WAPE": 1}', "PO")

    def test_a_weak_release_written_past_the_program_is_not_in_force(self) -> None:
        self.three(300_000, 400_000, 600_000)
        release = self.releases.build(replace(STRICT, min_groups=1), "PO")
        for action in ("approve", "publish"):
            self.sql("INSERT INTO ledger_events VALUES (NULL, 'x', 'x', '', 'x')")
            self.sql(
                "INSERT INTO release_decisions SELECT ?, ?, ?, 'x', max(id) FROM ledger_events",
                release.id,
                action,
                release.content_hash,
            )
        found = self.releases.active()
        self.assertEqual((None, release.id), (found.release_id, found.published))

    def test_an_approval_does_not_outlive_the_prices(self) -> None:
        self.three(300_000, 400_000, 600_000)
        name = self.releases.build(STRICT, "PO").id
        self.today = DAY_14
        self.releases.decide(name, ReleaseAction.APPROVE, "ổn", "PO")
        self.today = DAY_15
        with self.assertRaisesRegex(ConflictError, "quá thời hạn"):
            self.releases.decide(name, ReleaseAction.PUBLISH, "ổn", "PO")

    def test_one_old_price_among_new_ones_is_enough(self) -> None:
        self.three(300_000, 400_000, 600_000, observed_date="2026-12-20")
        self.add(seen("a2", "shop-a", 300_000), shops=SHOPS)
        self.publish()
        self.today = "2027-01-04"  # 15 days after the oldest, 7 after the newest
        self.assertIsNone(self.releases.active().release_id)

    def test_a_clock_set_back_does_not_make_prices_fresh(self) -> None:
        self.three(300_000, 400_000, 600_000)
        self.publish()
        self.today = "2026-12-27"
        self.assertIsNone(self.releases.active().release_id)

    def test_a_clock_set_back_before_the_day_of_the_release(self) -> None:
        self.three(300_000, 400_000, 600_000, observed_date="2026-12-20")
        self.publish()
        self.today = "2026-12-27"  # after the prices were seen, before they were released
        self.assertIsNone(self.releases.active().release_id)

    def test_prices_are_due_from_the_seventh_day(self) -> None:
        self.three(300_000, 400_000, 600_000)
        name = self.publish()
        self.today = "2027-01-03"
        self.assertEqual((), self.releases.active().due)
        self.today = "2027-01-04"
        found = self.releases.active()
        self.assertEqual((name, SHOPS, ()), (found.release_id, found.due, found.problems))

    def test_two_shops_that_turn_out_to_be_one_owner_end_the_release(self) -> None:
        self.three(300_000, 400_000, 600_000)
        self.publish()
        self.releases.join_owner(["shop-b"], "owner-shop-a", "", "cùng công ty", "PO")
        found = self.releases.active()
        self.assertIsNone(found.release_id)
        self.assertIn("không còn đủ 3 chủ", " ".join(found.problems))

    def test_enough_owners_left_do_not_save_a_number_that_no_longer_follows(self) -> None:
        def mismatch() -> None:
            self.releases.review("d", Verdict.MISMATCH, "khác giá", "PO")

        def join() -> None:  # four owners were counted, and three are left
            self.releases.join_owner(["shop-c"], "owner-shop-d", "", "cùng công ty", "PO")

        for change, why in ((mismatch, "không khớp"), (join, "đổi chủ")):
            with self.subTest(why):
                self.setUp()
                self.three(300_000, 400_000, 600_000)
                self.releases.join_owner(["shop-d"], "owner-shop-d", "", "giấy phép", "PO")
                self.add_fourth(1_000_000)
                name = self.publish()
                self.assertEqual(name, self.releases.active().release_id)
                change()
                found = self.releases.active()
                self.assertEqual((None, name), (found.release_id, found.published))
                self.assertIn(why, " ".join(found.problems))
                self.assertIsNotNone(self.price(STRICT))  # a new release can be built
                self.assertEqual(self.publish(), self.releases.active().release_id)

    def test_what_gives_no_price_does_not_end_a_release(self) -> None:
        self.three(300_000, 400_000, 600_000)
        crab = replace(SHRIMP, id="S2", label="khác")
        old = seen("other", "shop-d", spec_id="S2", observed_date="2026-12-20")
        self.add(old, shops=(*SHOPS, "shop-d"), specs=(SHRIMP, crab), checks=())
        self.releases.join_owner(["shop-d"], "owner-shop-d", "", "giấy phép", "PO")
        name = self.publish()
        self.today = "2027-01-04"  # 15 days after the price that was not enough
        found = self.releases.active()
        self.assertEqual((name, (), SHOPS), (found.release_id, found.problems, found.due))
        self.releases.decide_rights(
            ["shop-d"], RightsStatus.RESTRICTED, RightsScope.NONE, "x", "PO"
        )
        self.assertEqual(name, self.releases.active().release_id)

    def test_a_leak_among_others_is_told_and_stops_only_the_next_release(self) -> None:
        self.three(300_000, 400_000, 600_000)
        name = self.publish()
        pair = [
            next(n for n in map("n-{}".format, range(40)) if role_by_hash(n, 0.3) is role)
            for role in Role
        ]
        new = {
            "shops": (),
            "sources": tuple(Source(n, n, "same.example") for n in pair),
            "legacy_roles": False,
            "verification_share": 0.3,
        }
        self.add(**new)
        self.add(*(seen(n, n, source_url="https://same.example/1") for n in pair), **new)
        found = self.releases.active()
        self.assertEqual(name, found.release_id)
        self.assertIn("cả hai tập", " ".join(found.problems))
        self.assertIn("cả hai tập", " ".join(self.releases.blockers(name)))

    def test_only_what_could_be_published_is_locked(self) -> None:
        self.three(300_000, 400_000, 600_000)
        name = self.releases.build(STRICT, "PO").id
        self.today = DAY_15
        with self.assertRaisesRegex(ConflictError, "quá thời hạn"):
            self.releases.lock(name, '{"WAPE": 1}', "PO")

    def test_many_sites_of_one_owner_are_one_price(self) -> None:
        self.three(300_000, 400_000, 600_000)
        self.releases.join_owner(["shop-c", "shop-d"], "one", "", "cùng công ty", "PO")
        self.add_fourth(1_000_000)
        price = self.releases.compute(STRICT).prices[0]
        self.assertEqual((400_000, 3, 4), (price.price_per_kg, price.groups, price.observations))
        self.releases.join_owner(["shop-b"], "one", "", "cùng công ty", "PO")
        self.assertIsNone(self.price(STRICT))

    def test_revoking_does_not_bring_back_an_old_release(self) -> None:
        self.three(300_000, 400_000, 600_000)
        first = self.publish()
        self.today = DAY_14
        rows = (seen(f"new-{s}", s, observed_date=DAY_14) for s in SHOPS)
        report = PriceImporter(self.ledger, lambda: DAY_14).run(batch(*rows, shops=()), "test")
        self.assertEqual([], report.errors)
        second = self.publish(replace(STRICT, as_of=DAY_14, max_age_days=5))
        self.releases.decide(second, ReleaseAction.REVOKE, "x", "PO")
        self.assertEqual(first, self.releases.active().release_id)
        self.today = DAY_15
        self.assertIsNone(self.releases.active().release_id)

    def test_a_restored_ledger_follows_the_policy_of_today(self) -> None:
        self.three(300_000, 400_000, 600_000)
        name = self.publish()
        copy = back_up(self.path, self.folder / "copies").path
        self.releases.decide(name, ReleaseAction.REVOKE, "x", "PO")
        restore(copy, self.path, replace=True, safety_folder=self.folder / "copies")
        self.assertEqual(name, self.releases.active().release_id)  # the copy knows no better
        self.today = DAY_15
        self.assertIsNone(self.releases.active().release_id)

    def test_what_a_release_may_be_used_for_is_told(self) -> None:
        self.three(300_000, 400_000, 600_000)
        self.publish()
        self.assertEqual(RightsScope.LOCAL.value, self.releases.active().scope)
        public = replace(STRICT, scope=RightsScope.PUBLIC.value)
        self.assertIsNone(self.price(public))
        self.approve(*SHOPS, scope=RightsScope.PUBLIC)
        self.publish(public)
        self.assertEqual(RightsScope.PUBLIC.value, self.releases.active().scope)

    def test_trace_and_report_say_why(self) -> None:
        self.three(300_000, 400_000, 600_000)
        self.add_fourth()
        self.add(seen("p", "shop-a", promo=True), shops=(*SHOPS, "shop-d"), checks=())
        lines = self.releases.trace("S1", STRICT).lines
        reasons = {line.observation.id: line.reasons for line in lines if line.reasons}
        wanted = {"d": (Exclusion.OWNER.value,), "p": (Exclusion.PROMO.value,)}
        self.assertEqual(wanted, reasons)
        found = quality_report(self.ledger, STRICT)
        self.assertEqual((3, 4), (found.passing, found.passing_if_settled))
        self.assertEqual((1, 1, 4), (found.specs_priced, found.specs_if_settled, 4))
        self.assertEqual({"S1": 4}, found.owners_if_settled)
        self.assertEqual({Exclusion.OWNER.value: 1, Exclusion.PROMO.value: 1}, dict(found.reasons))

    def test_the_report_lists_what_to_read_again(self) -> None:
        old = {"product_name": "Tôm", "source_url": "https://shop-a.example/x"}
        self.add(
            seen("read-again", observed_date="2026-12-10", **old),
            seen("newer", observed_date="2026-12-27", **old),
            seen("due", "shop-b", observed_date="2026-12-21"),
            seen("too-old", "shop-c", observed_date="2026-12-01"),
            seen("fresh", "shop-c", observed_date="2026-12-22"),
            seen("promo", "shop-c", observed_date="2026-12-01", promo=True),
        )
        found = quality_report(self.ledger, STRICT)
        self.assertEqual([("too-old", 27), ("due", 7)], found.due)
        self.assertEqual(3, len(quality_report(self.ledger, STRICT, recheck_days=6).due))


class RightsPolicyTests(PolicyCase):
    def decide(self, basis: RightsBasis, **more) -> None:
        self.releases.decide_rights(
            ["shop-a"], RightsStatus.APPROVED, RightsScope.LOCAL, "x", "PO", basis=basis, **more
        )

    def test_silence_is_no_permission(self) -> None:
        for finding in TermsFinding:
            with self.subTest(finding):
                self.setUp()
                self.add(seen("a"), checks=(check("shop-a", finding),))
                if finding is TermsFinding.PERMITS:
                    self.decide(RightsBasis.TERMS)
                    self.assertIs(RightsStatus.APPROVED, self.ledger.state().rights_of("shop-a")[0])
                    continue
                for more in ({}, {"despite_terms": True}):
                    with self.assertRaises(ConflictError):
                        self.decide(RightsBasis.TERMS, **more)
                with self.assertRaises(ValidationError):
                    self.decide(RightsBasis.NONE)
                self.decide(RightsBasis.CONSENT, despite_terms=finding is TermsFinding.FORBIDS)
                self.assertIs(RightsStatus.APPROVED, self.ledger.state().rights_of("shop-a")[0])

    def test_the_database_refuses_what_has_no_basis(self) -> None:
        self.add(seen("a"))
        approved = RightsDecision("shop-a", RightsStatus.APPROVED, RightsScope.LOCAL, "x")
        owner = OwnerGroup(
            "o", "o", OwnerStatus.CONFIRMED, Role.CALIBRATION, RoleBasis.JOINED, "giấy phép"
        )
        for changes in (
            Changes(decisions=(approved,)),
            Changes(decisions=(replace(approved, basis=RightsBasis.TERMS),)),  # terms are silent
            Changes(groups=(owner,)),
        ):
            with self.subTest(changes), self.assertRaises(ConflictError):
                self.ledger.append("x", "x", "", lambda s, k, c=changes: c)


class OwnerPolicyTests(PolicyCase):
    def own(self, shop: str, group: str, basis: OwnerBasis, evidence: str, name: str = "") -> None:
        self.releases.join_owner([shop], group, name, evidence, "PO", basis=basis)

    def test_an_owner_needs_something_to_be_verified_by(self) -> None:
        self.add(seen("a"))
        for basis, evidence in (
            (OwnerBasis.NONE, "nhìn giống"),
            (OwnerBasis.LEGAL_ENTITY, "trang liên hệ"),  # whose name?
            (OwnerBasis.TAX_CODE, "trang liên hệ"),
            (OwnerBasis.TAX_CODE, "0123456789"),
            (OwnerBasis.TAX_CODE, "MST 0123456787, CCCD 012345678901"),
            (OwnerBasis.OWNERSHIP_PROOF, "CCCD 012 345 678 901"),
            (OwnerBasis.OWNERSHIP_PROOF, "CCCD 012-345-678-901"),
            (OwnerBasis.OWNERSHIP_PROOF, "CCCD 012\u00a0345\u00a0678\u00a0901"),
        ):
            with self.subTest(basis=basis, evidence=evidence), self.assertRaises(ValidationError):
                self.own("shop-a", "o", basis, evidence)
        self.own("shop-a", "o", OwnerBasis.LEGAL_ENTITY, "trang liên hệ", "Công ty A")
        self.assertTrue(self.ledger.state().owner_of("shop-a").verified)
        with self.assertRaisesRegex(ConflictError, "chủ o"):  # its name, given as an identifier
            self.own("shop-b", "Công ty A", OwnerBasis.OWNERSHIP_PROOF, "giấy phép")
        page = "MST 0123456787, 29/12/2026, https://x.example/202612291234"
        self.own("shop-b", "o2", OwnerBasis.TAX_CODE, page)  # a day and an address are no person

    def test_one_company_is_not_two_owners(self) -> None:
        self.add(seen("a"))
        self.own("shop-a", "o1", OwnerBasis.TAX_CODE, "MST 0123456787", "Công ty A")
        for evidence, name in (
            ("MST 0123456787-002", "B"),
            ("MST 0123 456 787", "B"),
            ("giấy phép", " công ty  a "),
            ("giấy phép", unicodedata.normalize("NFD", "Công ty A")),
        ):
            with self.subTest(name), self.assertRaisesRegex(ConflictError, "o1"):
                self.own("shop-b", "o2", OwnerBasis.OWNERSHIP_PROOF, evidence, name)
        self.own("shop-b", "o1", OwnerBasis.TAX_CODE, "MST 0123456787")
        # An owner that no shop is left with does not stand in the way of a corrected one.
        self.releases.join_owner(
            SHOPS[:2], "o3", "Công ty A", "MST 0123456787", "PO", basis=OwnerBasis.TAX_CODE
        )
        self.assertEqual("o3", self.ledger.state().owner_of("shop-a").id)

    def test_what_an_owner_is_known_by_is_on_its_own_record(self) -> None:
        """Else the code given for shop-b would be forgotten, and shop-c be a second owner."""
        self.add(seen("a"))
        self.own("shop-a", "o1", OwnerBasis.OWNERSHIP_PROOF, "giấy phép")
        with self.assertRaisesRegex(ConflictError, "mã mới"):
            self.own("shop-b", "o1", OwnerBasis.TAX_CODE, "MST 0123456787")
        with self.assertRaisesRegex(ConflictError, "mã mới"):
            self.own("shop-b", "o1", OwnerBasis.LEGAL_ENTITY, "trang liên hệ", "Công ty A")
        self.releases.join_owner(
            SHOPS[:2], "o2", "Công ty A", "MST 0123456787", "PO", basis=OwnerBasis.TAX_CODE
        )
        with self.assertRaisesRegex(ConflictError, "o2"):
            self.own("shop-c", "o3", OwnerBasis.TAX_CODE, "MST 0123456787")

    def test_one_site_is_not_two_owners(self) -> None:
        twin = Source("twin", "twin", "www.shop-a.example")
        self.add(seen("a"), sources=(*(Source(s, s, f"{s}.example") for s in SHOPS), twin))
        self.own("shop-a", "o1", OwnerBasis.OWNERSHIP_PROOF, "giấy phép")
        with self.assertRaisesRegex(ConflictError, "o1"):
            self.own("twin", "o2", OwnerBasis.OWNERSHIP_PROOF, "giấy phép")
        self.own("twin", "o1", OwnerBasis.OWNERSHIP_PROOF, "giấy phép")

    def test_the_number_of_a_person_stays_out_of_a_decision_too(self) -> None:
        self.add(seen("a"))
        with self.assertRaisesRegex(ValidationError, "cá nhân"):
            self.releases.decide_rights(
                ["shop-a"], RightsStatus.RESTRICTED, RightsScope.NONE, "CCCD 012345678901", "PO"
            )


class OlderLedgerTests(PolicyCase):
    """A ledger and releases made before the policy: readable, reproducible, not in force."""

    def setUp(self) -> None:
        super().setUp()
        self.path = self.folder / "old.sqlite3"
        steps = sqlite_ledger.load_migrations(sqlite_ledger.MIGRATIONS)
        with closing(sqlite3.connect(self.path, isolation_level=None)) as connection:
            migrate(connection, steps[:1], sqlite_ledger.APPLICATION_ID)
        self.ledger = SqlitePriceLedger(self.path)
        self.importer = PriceImporter(self.ledger, lambda: TODAY)
        self.releases = Desk(self.ledger, lambda: self.today)

    def fill(self) -> str:
        """A published release of version 1, which knew no basis. An owner nobody confirmed and a
        promotion counted then."""
        insert = sqlite_ledger._insert

        def without_basis(connection, table, event, rows):
            kept = [{k: v for k, v in row.items() if k != "basis"} for row in rows]
            insert(connection, table, event, kept)

        owners = [
            OwnerGroup(
                f"owner-{shop}",
                shop,
                OwnerStatus.CONFIRMED,
                Role.CALIBRATION,
                RoleBasis.JOINED,
                "giấy phép",
            )
            for shop in SHOPS[:2]
        ]
        rights = [
            RightsDecision(shop, RightsStatus.APPROVED, RightsScope.LOCAL, "đã hỏi")
            for shop in SHOPS
        ]
        settled = Changes(
            groups=tuple(owners),
            owners=tuple(zip(SHOPS, (owner.id for owner in owners), strict=False)),
            decisions=tuple(rights),
        )
        prices = zip(SHOPS, (300_000, 400_000, 600_000), strict=True)
        rows = [seen(s, s, p, promo=s == "shop-a") for s, p in prices]
        rules = ReleaseRules(as_of=TODAY, min_groups=1, max_age_days=30, version=OLDER_RULES)
        with mock.patch.object(sqlite_ledger, "_insert", without_basis):
            self.importer.run(batch(*rows), "test")
            self.ledger.append("settle", "PO", "", lambda s, k: settled)
            release = self.releases.build(rules, "PO")
            for action in (ReleaseAction.APPROVE, ReleaseAction.PUBLISH):
                decision = ReleaseDecision(release.id, action, release.content_hash, "x")
                done = Changes(release_decisions=(decision,))
                self.ledger.append(action.value, "PO", "", lambda s, k, done=done: done)
        return release.id

    def test_history_can_be_worked_out_again_but_not_used(self) -> None:
        name = self.fill()
        self.assertEqual([(1,)], self.sql("PRAGMA user_version"))
        before = self.ledger.release(name)
        self.assertEqual(400_000, before.prices[0].price_per_kg)
        rules = json.loads(self.sql("SELECT rules FROM price_releases")[0][0])
        self.assertNotIn("with_promo", rules)  # as it was written then
        copy = back_up(self.path, self.folder / "copies").path  # of version 1
        self.ledger = SqlitePriceLedger.open(self.path)
        self.releases = Desk(self.ledger, lambda: self.today)
        self.assertEqual([(2,)], self.sql("PRAGMA user_version"))
        for step in ("upgraded", "restored"):
            with self.subTest(step):
                self.assertEqual([], self.ledger.damage())
                self.assertEqual(before, self.ledger.release(name))
                self.assertTrue(self.releases.reproduces(name))
                found = self.releases.active()
                self.assertEqual((None, name), (found.release_id, found.published))
                self.assertIn("phiên bản quy tắc khác", found.problems[0])
                self.assertIsNone(self.price(STRICT))  # rights and owners without a basis
                self.assertEqual(0, quality_report(self.ledger, STRICT).owners_verified)
            self.assertEqual((), verify(copy).problems)
            restore(copy, self.path, replace=True, safety_folder=self.folder / "copies")

    def test_an_old_owner_is_verified_under_a_new_identifier(self) -> None:
        self.fill()
        self.ledger = SqlitePriceLedger.open(self.path)
        self.releases = Desk(self.ledger, lambda: self.today)
        with self.assertRaisesRegex(ConflictError, "mã mới"):
            self.releases.join_owner(["shop-a"], "owner-shop-a", "", "giấy phép", "PO")
        self.releases.join_owner(["shop-a"], "new-a", "", "giấy phép", "PO")
        self.assertTrue(self.ledger.state().owner_of("shop-a").verified)

    def test_a_new_release_says_which_rules_made_it(self) -> None:
        self.assertEqual("price-rules-3", RULE_VERSION)
        with self.assertRaises(ValidationError):
            self.releases.compute(replace(STRICT, version="price-rules-1"))
        with self.assertRaises(ValidationError):  # they would be lost when it is stored
            self.releases.compute(replace(STRICT, version=OLDER_RULES, with_promo=True))


if __name__ == "__main__":
    unittest.main()
