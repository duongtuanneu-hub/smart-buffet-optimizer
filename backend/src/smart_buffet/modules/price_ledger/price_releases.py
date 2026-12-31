"""Price releases: built from observations, checked, approved by the owner, published, revoked.

A release is a snapshot. Rebuilding it from the ledger as it was then must give the same content.
"""

from __future__ import annotations

import json
import random
import re
from collections import defaultdict
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, replace
from datetime import date, timedelta
from itertools import chain

from smart_buffet.modules.price_ledger.identity import flat, marks, owner_marks, says_who, tax_codes
from smart_buffet.modules.price_ledger.ledger_ports import (
    Changes,
    KnownObservations,
    LedgerState,
    PriceLedgerRepository,
)
from smart_buffet.modules.price_ledger.ledger_quality import (
    by_ingredient,
    counting_owner,
    judged,
    leaks,
    linked_shops,
    once,
    readings_of,
    rights_allow,
    visible,
)
from smart_buffet.modules.price_ledger.models import (
    OLDER_RULES,
    POLICY,
    RULE_VERSION,
    Observation,
    OwnerBasis,
    OwnerGroup,
    OwnerStatus,
    Release,
    ReleaseAction,
    ReleaseDecision,
    ReleaseEvidence,
    ReleasePrice,
    ReleaseRules,
    Review,
    RightsBasis,
    RightsDecision,
    RightsScope,
    RightsStatus,
    Role,
    RoleBasis,
    TermsFinding,
    Verdict,
    VerificationLock,
    VerificationOpening,
    age_days,
    content_hash,
    dataset_fingerprint,
    fingerprint,
    price_of,
    refuses,
    release_of,
)
from smart_buffet.modules.price_ledger.price_import import Settled, twins_of
from smart_buffet.shared.errors import ConflictError, NotFoundError, ValidationError


@dataclass(frozen=True)
class TraceLine:
    observation: Observation
    seller: str
    owner: OwnerGroup
    rights: RightsStatus
    counted: bool
    reasons: tuple[str, ...]
    replaced_by: str | None
    price_visible: bool
    rights_evidence: str  # of the owner's latest decision, empty when there is none


@dataclass(frozen=True)
class Trace:
    spec_id: str
    label: str
    price: ReleasePrice | None
    lines: tuple[TraceLine, ...]
    dishes: tuple[str, ...]


@dataclass(frozen=True)
class InForce:
    release_id: str | None  # what may be used now
    published: str | None  # the latest published and not revoked, in force or not
    problems: tuple[str, ...]
    scope: str = ""  # what it may be used for: prices for this machine are not for the public
    due: tuple[str, ...] = ()  # observations to read again before they are too old


class PriceReleases:
    def __init__(self, ledger: PriceLedgerRepository, today: Callable[[], str]) -> None:
        self._ledger = ledger
        self._today = today

    # -- Building ------------------------------------------------------------------------------

    def compute(self, rules: ReleaseRules, as_of_event: int | None = None) -> Release:
        """Reads only. Whatever is added later does not change what an event gives."""
        if rules.min_groups is not None and rules.min_groups < 1:
            raise ValidationError("min_groups", "phải từ 1 trở lên")
        if rules.max_age_days is not None and rules.max_age_days < 0:
            raise ValidationError("max_age_days", "không được âm")
        if set(rules.assumed_findings) - {f.value for f in TermsFinding}:
            raise ValidationError("assumed_findings", "không có kết quả kiểm tra điều khoản này")
        if TermsFinding.FORBIDS in rules.assumed_findings:
            raise ValidationError("assumed_findings", "không giả định được khi điều khoản cấm")
        if rules.version not in (RULE_VERSION, OLDER_RULES):
            raise ValidationError("version", "không tính được theo phiên bản quy tắc này")
        if rules.older and (rules.with_promo or rules.assumed_owners):
            raise ValidationError("version", "quy tắc cũ chưa có các giả định này")
        state = self._ledger.state(as_of_event)
        if not state.event:
            raise ConflictError("sổ giá chưa có dữ liệu")
        prices, evidence = [], list[ReleaseEvidence]()
        unplaced = by_ingredient(self._ledger.observations(state.event, spec_id=""))
        for spec_id in state.specs:
            rows = self._ledger.observations(state.event, spec_id=spec_id)
            counted = [
                (row, counting_owner(row.source_id, state, rules))
                for row, why in judged(rows, unplaced, state, rules)
                if not why
            ]
            price, proof = price_of(spec_id, counted, rules)
            prices.append(price)
            evidence += proof
        return release_of(rules, state.event, self._dataset(state), prices, evidence)

    def _dataset(self, state: LedgerState) -> str:
        """The version of the data: every record that can change a price, as of one event."""
        return dataset_fingerprint(
            {
                "observation": self._ledger.observation_hashes(state.event),
                "correction": sorted(content_hash(c) for c in state.corrections.values()),
                "review": sorted(
                    f"{i}:{fingerprint([content_hash(r) for r in rows])}"
                    for i, rows in state.reviews.items()
                ),
                "spec": sorted(content_hash(s) for s in state.specs.values()),
                "source": (
                    fingerprint(
                        [
                            source,
                            state.sites[source],
                            [content_hash(state.groups[g]) for g in state.owners[source]],
                            list(state.rights_of(source)),
                            check.finding if (check := state.latest_check(source)) else "",
                        ]
                    )
                    for source in sorted(state.sources)
                ),
            }
        )

    def build(self, rules: ReleaseRules, actor: str, note: str = "") -> Release:
        """Stores a draft, or a simulation. The same data and rules give the stored one again."""
        release = self.compute(rules)

        def change(state: LedgerState, known: KnownObservations) -> Changes:
            return Changes() if release.id in state.releases else Changes(releases=(release,))

        self._ledger.append("build_release", actor, note or release.id, change)
        return self._ledger.release(release.id)

    def reproduces(self, release_id: str) -> bool:
        stored = self._ledger.release(release_id)
        if stored.rule_version not in (RULE_VERSION, OLDER_RULES):
            raise ConflictError("bản giá được tính bằng phiên bản quy tắc khác")
        # Its own rows are compared too: they could have been changed behind the ledger's back.
        again = release_of(
            stored.rules, stored.ledger_event, stored.dataset_hash, stored.prices, stored.evidence
        )
        return again == stored and self.compute(stored.rules, stored.ledger_event) == stored

    # -- Tracing -------------------------------------------------------------------------------

    def trace(self, spec_id: str, rules: ReleaseRules, release_id: str | None = None) -> Trace:
        """Every observation of a specification, counted or not and why."""
        release = self._ledger.release(release_id) if release_id else None
        if release:
            rules = release.rules
        state = self._ledger.state(release.ledger_event if release else None)
        if spec_id not in state.specs:
            raise NotFoundError("specification not found")
        rows = self._ledger.observations(state.event, spec_id=spec_id)
        unplaced = by_ingredient(self._ledger.observations(state.event, spec_id=""))
        reasons = list(judged(rows, unplaced, state, rules))
        # What may be shown depends on today, not on when the release was built.
        opened = self._opened(self._ledger.state())
        if release:
            price = next(p for p in release.prices if p.spec_id == spec_id)
        else:
            counted = [
                (row, counting_owner(row.source_id, state, rules))
                for row, why in reasons
                if not why
            ]
            price = price_of(spec_id, counted, rules)[0]
        return Trace(
            spec_id,
            state.specs[spec_id].label,
            price,
            tuple(
                TraceLine(
                    row,
                    state.sources[row.source_id].name,
                    counting_owner(row.source_id, state, rules),
                    # The rights of the shop say nothing about a page that is not its own.
                    state.rights_of(row.source_id)[0]
                    if state.own_page(row)
                    else RightsStatus.UNCLEAR,
                    not why,
                    tuple(reason.value for reason in why),
                    c.replacement_id if (c := state.corrections.get(row.id)) else None,
                    visible(row, state) or row.id in opened,
                    decisions[-1][1].evidence
                    if (decisions := state.decisions.get(row.source_id)) and state.own_page(row)
                    else "",
                )
                for row, why in reasons
            ),
            tuple(
                f"{state.dishes[link.dish_id].name} ({link.state})"
                for link in state.dish_ingredients
                if link.spec_id == spec_id
            ),
        )

    def _opened(self, state: LedgerState) -> frozenset[str]:
        """Observations shown by an earlier opening."""
        shown = set[str]()
        previous = 0
        for event, opening in state.openings:
            locked, lock = state.locks[opening.lock_id]
            rules = state.releases[lock.release_id].rules  # those of the day it was opened
            then = self._ledger.state(event)
            shown |= {row.id for row in self._openable(then, max(previous, locked), lock, rules)}
            previous = event
        return frozenset(shown)

    def _openable(
        self, state: LedgerState, after: int, lock: VerificationLock, rules: ReleaseRules
    ) -> list[Observation]:
        """What opening this lock shows: of each product, only the newest reading."""
        rows = _fit_to_judge(
            self._ledger.observations(state.event, after=after), state, lock, rules
        )
        if rules.older or not rows:
            return rows
        # Also those recorded before the lock on its very day: they can say otherwise.
        eve = (date.fromisoformat(lock.locked_on) - timedelta(days=1)).isoformat()
        every = self._ledger.observations(state.event, after=after, or_seen_after=eve)
        readings = readings_of(every, state)
        chosen = once((row for row in rows if not readings.against(row)), readings)
        return [row for row in rows if row.id in chosen]

    # -- The owner's decisions -----------------------------------------------------------------

    def decide_rights(
        self,
        source_ids: Iterable[str],
        status: RightsStatus,
        scope: RightsScope,
        evidence: str,
        actor: str,
        *,
        basis: RightsBasis = RightsBasis.NONE,
        despite_terms: bool = False,
    ) -> int:
        """One decision for a batch of sources (D-82).

        An approval rests on terms that permit the use, or on a written consent. Approving
        against what a page says must be meant, and needs the consent.
        """
        wanted = tuple(dict.fromkeys(source_ids))
        if not evidence.strip():
            raise ValidationError("evidence", "cần ghi căn cứ")
        _refuse_personal(evidence)
        if status not in (RightsStatus.APPROVED, RightsStatus.RESTRICTED):
            raise ValidationError("status", "chỉ duyệt hoặc hạn chế")
        if (status is RightsStatus.APPROVED) == (scope is RightsScope.NONE):
            raise ValidationError("scope", "duyệt thì cần phạm vi, hạn chế thì không")
        if (status is RightsStatus.APPROVED) == (basis is RightsBasis.NONE):
            raise ValidationError(
                "basis", "duyệt thì cần điều khoản cho phép hoặc văn bản đồng ý, hạn chế thì không"
            )

        def change(state: LedgerState, known: KnownObservations) -> Changes:
            _need_sources(state, wanted)
            if status is RightsStatus.APPROVED:
                unchecked = [s for s in wanted if not state.checks.get(s)]
                if unchecked:
                    raise ConflictError(f"chưa kiểm tra điều khoản: {', '.join(unchecked)}")
                against = [
                    s
                    for s in wanted
                    if ((check := state.latest_check(s)) and refuses(check))
                    or state.refused_elsewhere(s)
                ]
                if against and not (despite_terms and basis is RightsBasis.CONSENT):
                    raise ConflictError(
                        f"trang web không cho phép hoặc đang bị hạn chế: {', '.join(against)}; "
                        "chỉ duyệt khi có văn bản đồng ý, bằng --consent --despite-terms"
                    )
                silent = [
                    s
                    for s in wanted
                    if (check := state.latest_check(s))
                    and check.finding is not TermsFinding.PERMITS
                ]
                if silent and basis is RightsBasis.TERMS:
                    raise ConflictError(
                        f"điều khoản đã ghi không cho phép rõ ràng: {', '.join(silent)}; "
                        "cần văn bản đồng ý của nơi bán"
                    )
            return Changes(
                decisions=tuple(RightsDecision(s, status, scope, evidence, basis) for s in wanted)
            )

        return self._must(self._ledger.append("rights", actor, evidence, change))

    def join_owner(
        self,
        source_ids: Iterable[str],
        group_id: str,
        name: str,
        evidence: str,
        actor: str,
        *,
        basis: OwnerBasis,
    ) -> OwnerGroup:
        """Record who really stands behind these shops, and how that was verified (D-81).

        One legal entity or tax code is one owner, whatever identifier it is given here. When they
        were on both sides, the owner becomes calibration: prices already used to choose
        a number can never judge it. Its old verification rows then stop counting.
        """
        wanted = tuple(dict.fromkeys(source_ids))
        if not wanted or not group_id.strip() or not evidence.strip():
            raise ValidationError("evidence", "cần nơi bán, mã chủ sở hữu và căn cứ")
        if basis is OwnerBasis.NONE:
            raise ValidationError(
                "basis", "cần xác minh bằng pháp nhân, mã số thuế hoặc bằng chứng"
            )
        if basis is OwnerBasis.LEGAL_ENTITY and not name.strip():
            raise ValidationError("name", "cần tên đầy đủ của pháp nhân")
        if basis is OwnerBasis.TAX_CODE and not tax_codes(evidence):
            raise ValidationError(
                "evidence",
                "cần mã số thuế đúng của tổ chức, 10 hoặc 13 chữ số; hộ kinh doanh dùng số"
                " định danh cá nhân thì không ghi số đó, hãy dùng bằng chứng sở hữu khác",
            )
        _refuse_personal(group_id, name, evidence)
        made: list[OwnerGroup] = []

        def change(state: LedgerState, known: KnownObservations) -> Changes:
            _need_sources(state, wanted)
            existing = state.groups.get(group_id)
            if existing and existing.status is not OwnerStatus.CONFIRMED:
                raise ConflictError("mã này là nhóm tạm của một nơi bán, hãy chọn mã khác")
            if existing and not existing.verified:
                raise ConflictError("chủ này được ghi khi chưa cần căn cứ, hãy tạo mã mới")
            if group_id in state.outdated_owners:
                raise ConflictError("chủ này đã được ghi lại đúng hơn dưới mã khác, hãy dùng mã đó")
            roles = {state.owner_of(s).role for s in wanted}
            group = existing or OwnerGroup(
                group_id,
                name or group_id,
                OwnerStatus.CONFIRMED,
                Role.CALIBRATION if Role.CALIBRATION in roles else Role.VERIFICATION,
                RoleBasis.JOINED,
                evidence,
                basis,
            )
            same = _same_owner(state, group, wanted)
            if same:
                raise ConflictError(
                    f"trùng tên pháp nhân, mã số thuế hoặc trang web với chủ {', '.join(same)}; "
                    "một chủ chỉ có một mã, hãy dùng mã đó"
                )
            if existing and marks(name, evidence) - owner_marks(existing):
                # The owner on record cannot be added to, and a note nobody compares would let the
                # same company become a second owner later.
                raise ConflictError(
                    f"chủ {group_id} được ghi với tên hoặc mã số thuế khác; hãy tạo mã mới cho"
                    " tất cả nơi bán của chủ này, với căn cứ ghi đủ"
                )
            if not any(says_who(group)) and (left := _splits(state, group_id, wanted)):
                raise ConflictError(
                    f"{', '.join(left)} đang chung chủ với nơi bán khác; tách ra thì cần tên pháp"
                    " nhân hoặc mã số thuế của chủ mới, nếu không một chủ sẽ thành hai"
                )
            if group.role is Role.VERIFICATION and Role.CALIBRATION in roles:
                raise ConflictError("chủ này đang ở tập kiểm chứng; hãy tạo mã mới cho tất cả")
            made.append(group)
            return Changes(
                groups=() if existing else (group,), owners=tuple((s, group_id) for s in wanted)
            )

        # A shop that joins an owner on record has its own basis, which only this note holds.
        self._ledger.append("owner", actor, f"{basis}: {evidence}", change)
        return made[0]

    def sample(self, size: int, seed: int) -> list[Observation]:
        """Rows for the owner to compare with their page. The seed makes the choice repeatable."""
        state = self._ledger.state()
        rows = [
            row
            for row in self._ledger.observations(state.event)
            if row.id not in state.corrections
            and row.price is not None
            and visible(row, state)
            and row.id not in state.reviews
        ]
        chosen = random.Random(seed).sample(rows, min(size, len(rows)))  # noqa: S311
        return sorted(chosen, key=lambda row: row.id)

    def review(self, observation_id: str, verdict: Verdict, note: str, actor: str) -> Settled:
        """Holds for the same record under other identifiers too, or one of those would count."""
        row = self._ledger.observation(observation_id)  # raises when there is none
        done: list[Settled] = []

        def change(state: LedgerState, known: KnownObservations) -> Changes:
            shown = visible(row, state)
            copies, alike = twins_of(state, known, row) if shown else ((), ())
            done.append(Settled(0, copies, alike, not shown))
            also = f"{note} (trùng với {observation_id})".strip()
            return Changes(
                reviews=(
                    Review(observation_id, verdict, actor, note),
                    *(Review(name, verdict, actor, also) for name in copies),
                )
            )

        event = self._must(self._ledger.append("review", actor, note or verdict.value, change))
        return replace(done[-1], event=event)

    # -- Publishing ----------------------------------------------------------------------------

    def blockers(self, release_id: str) -> list[str]:
        """What stands between a release and its publication, apart from the owner's approval."""
        release = self._ledger.release(release_id)
        rows = self._behind(release)
        state = self._ledger.state()
        return self._settled(release, rows) + self._standing(release, rows, state) + _leaking(state)

    def _settled(self, release: Release, rows: Sequence[Observation]) -> list[str]:
        """What nobody else's writing can change, so it is worked out without making them wait."""
        today = self._today()
        found = POLICY.broken_by(release.rules)
        if not _priced(release):
            found.append("không có giá nào")
        found += _early(release, today)
        found += _aged(release, rows, today)
        if release.rule_version == RULE_VERSION and not self.reproduces(release.id):
            found.append("lập lại không cho cùng nội dung")
        return found

    def decide(self, release_id: str, action: ReleaseAction, note: str, actor: str) -> int:
        """Approve, publish or revoke. The approval is for this exact content."""
        if not note.strip():
            raise ValidationError("note", "cần ghi lý do hoặc căn cứ")
        release = self._ledger.release(release_id)
        rows = self._behind(release)
        settled = [] if action is ReleaseAction.REVOKE else self._settled(release, rows)

        def change(state: LedgerState, known: KnownObservations) -> Changes:
            if action is ReleaseAction.REVOKE:
                if release_id not in _published(state):
                    raise ConflictError("bản giá này đang không được phát hành")
            elif blocked := settled + self._standing(release, rows, state) + _leaking(state):
                raise ConflictError("BLOCKED: " + "; ".join(blocked))
            decision = ReleaseDecision(release_id, action, release.content_hash, note)
            return Changes(release_decisions=(decision,))

        return self._must(self._ledger.append(action.value, actor, note, change))

    def active(self) -> InForce:
        """The latest published release that was not revoked, while its prices still stand.

        Anything wrong with them puts it out of force: a price too old or read again since, a
        source without rights, shops that turned out to be one owner, a row corrected since. Its
        numbers no longer follow from what is known, and the way back is a new release.
        """
        state, today = self._ledger.state(), self._today()
        published = _published(state)
        if not published:
            return InForce(None, None, ())
        name = published[-1]
        release = self._ledger.release(name)
        rows = self._behind(release)
        problems = (
            *POLICY.broken_by(release.rules),
            *_early(release, today),
            *self._standing(release, rows, state),
            *_aged(release, rows, today),
        )
        due = tuple(row.id for row in rows if age_days(row, today) >= POLICY.recheck_days)
        # A leak spoils the verification, not a price: it is told, and stops the next release.
        told = (*problems, *_leaking(state))
        return InForce(None if problems else name, name, told, release.rules.scope, due)

    def _behind(self, release: Release) -> list[Observation]:
        """The rows its prices rest on. A specification with too few owners has rows on record but
        no price, and what happens to those changes nothing."""
        priced = set(_priced(release))
        return [row for row in self._ledger.evidence_of(release.id) if row.spec_id in priced]

    def _standing(
        self, release: Release, rows: Sequence[Observation], now: LedgerState
    ) -> list[str]:
        """What has turned up since the release was built. Cheap: it runs while others wait."""
        found = _wrong_since(release, rows, now)
        if release.rules.older:
            return found
        # Those it knew were judged then. One seen after its day was left out, not unknown.
        sources = {row.source_id for row in rows}
        later = self._ledger.observations(
            now.event, after=release.ledger_event, or_seen_after=release.rules.as_of
        )
        # A row found wrong then, and right since, stands beside the others again.
        again = (
            self._ledger.observation(name)
            for name, verdicts in now.reviews.items()
            if len(verdicts) > 1 and not now.rejected(name)
        )
        newer = {row.id: row for row in chain(later, again) if row.source_id in sources}
        if not newer:
            return found
        readings = readings_of(({row.id: row for row in rows} | newer).values(), now)
        if passed := [row.id for row in rows if readings.against(row)]:
            found.append(
                "có lần đọc mới hơn, hoặc cùng ngày mà trái nhau, của sản phẩm trong các quan sát"
                f" {', '.join(passed[:5])}; hãy lập bản mới"
            )
        return found

    # -- Verification --------------------------------------------------------------------------

    def lock(self, release_id: str, metrics: str, actor: str) -> VerificationLock:
        """Fix the release, its rules and the measures before any price of the new set is seen."""
        release = self._ledger.release(release_id)
        try:
            wanted = json.loads(metrics)
        except (ValueError, RecursionError) as error:
            raise ValidationError("metrics", "phải là JSON") from error
        if not isinstance(wanted, dict) or not wanted:
            raise ValidationError("metrics", "cần ít nhất một chỉ số và ngưỡng của nó")
        # A set can be opened once, so it may only judge a release that could be published.
        if blocked := self.blockers(release_id):
            raise ConflictError("BLOCKED, không khóa được: " + "; ".join(blocked))
        text = json.dumps(wanted, ensure_ascii=False, sort_keys=True)
        try:
            text.encode()
        except UnicodeEncodeError as error:  # half a character, written as \ud800
            raise ValidationError("metrics", "có ký tự hỏng") from error
        name = f"lock-{fingerprint([release.content_hash, text])[:10]}"
        lock = VerificationLock(
            name, release_id, release.content_hash, release.dataset_hash, text, self._today()
        )

        def change(state: LedgerState, known: KnownObservations) -> Changes:
            if name in state.locks:
                return Changes()
            if late := self._standing(release, self._behind(release), state) + _leaking(state):
                raise ConflictError("BLOCKED, không khóa được: " + "; ".join(late))
            return Changes(locks=(lock,))

        self._ledger.append("lock_verification", actor, release_id, change)
        return self._ledger.state().locks[name][1]

    def open_verification(self, lock_id: str, reason: str, actor: str) -> tuple[Observation, ...]:
        """Show the verification prices recorded since the lock, once. The opening is on record."""
        if not reason.strip():
            raise ValidationError("reason", "cần ghi lý do mở")
        found = self._ledger.state().locks.get(lock_id)
        if found is None:
            raise NotFoundError("lock not found")
        locked, lock = found
        # Before others have to wait: neither the lock nor what it holds can change any more.
        release = self._ledger.release(lock.release_id)
        if broken := POLICY.broken_by(release.rules):
            raise ConflictError("BLOCKED: " + "; ".join(broken))
        unchanged = release.content_hash == lock.content_hash and self.reproduces(release.id)
        used = {row.source_id for row in self._behind(release)}
        shown: list[Observation] = []

        def change(state: LedgerState, known: KnownObservations) -> Changes:
            if any(opening.lock_id == lock_id for _, opening in state.openings):
                raise ConflictError("khóa này đã mở một lần; lần kiểm chứng sau cần tập mới")
            if leaks(state):
                raise ConflictError("BLOCKED: có dấu hiệu một chủ ở cả hai tập")
            if not unchanged:
                raise ConflictError("BLOCKED: dữ liệu hoặc quy tắc đã đổi sau khi khóa")
            previous = max((event for event, _ in state.openings), default=0)
            shown.extend(self._openable(state, max(locked, previous), lock, release.rules))
            if not shown:
                raise ConflictError(
                    "BLOCKED: chưa có quan sát kiểm chứng nào vừa đọc vừa ghi sau khi khóa,"
                    " không phải giá khuyến mãi, là lần đọc mới nhất của sản phẩm và không trái lần"
                    " khác cùng ngày, từ đúng trang của một nguồn đã được duyệt và đã xác minh chủ"
                )
            # A price withdrawn since still shaped the locked release.
            linked = linked_shops(state, state.every_page)
            built_from = {linked[source] for source in used}
            same = sorted({r.source_id for r in shown if linked[r.source_id] in built_from})
            if same:
                raise ConflictError(
                    "BLOCKED: nơi bán kiểm chứng có liên hệ với nơi bán đã tạo ra bản giá bị khóa:"
                    f" {', '.join(same[:5])}; hãy rút giá của các nơi bán này,"
                    " hoặc khóa một bản giá không dùng nơi bán có liên hệ với chúng"
                    " rồi đọc giá kiểm chứng mới"
                )
            return Changes(openings=(VerificationOpening(lock_id, len(shown), reason),))

        self._ledger.append("open_verification", actor, reason, change)
        return tuple(shown)

    @staticmethod
    def _must(event: int | None) -> int:
        assert event is not None
        return event


def _closed_sources(release: Release, rows: Iterable[Observation], now: LedgerState) -> list[str]:
    sources = {row.source_id for row in rows}
    return sorted(s for s in sources if not rights_allow(s, now, release.rules))


def _other_pages(rows: Iterable[Observation], now: LedgerState) -> list[str]:
    """None in a release built by the present rules; one built by older rules can have some."""
    return [row.id for row in rows if not now.own_page(row)]


def _priced(release: Release) -> list[str]:
    return [price.spec_id for price in release.prices if price.price_per_kg]


def _few_owners(release: Release, rows: Iterable[Observation], now: LedgerState) -> list[str]:
    """Published prices that fewer verified owners stand behind than the policy asks for: some
    turned out to be one owner, or their observations were corrected or found wrong."""
    owners = defaultdict[str | None, set[str]](set)
    for row in rows:
        owner = now.company_of(row.source_id)
        if owner.verified and not now.rejected(row.id):
            owners[row.spec_id].add(owner.id)
    return [spec for spec in _priced(release) if len(owners[spec]) < POLICY.min_groups]


def _aged(release: Release, rows: Iterable[Observation], today: str) -> list[str]:
    """The age counts to today, whatever day the release was built for. Below zero the clock of
    this machine is wrong, and then nobody knows how old a price is."""
    limit = POLICY.max_age_days
    if release.rules.max_age_days is not None:
        limit = min(limit, release.rules.max_age_days)
    old = [row.id for row in rows if not 0 <= age_days(row, today) <= limit]
    if not old:
        return []
    return [f"có quan sát đã quá thời hạn tính đến hôm nay: {', '.join(old[:5])}"]


def _wrong_since(release: Release, rows: Sequence[Observation], now: LedgerState) -> list[str]:
    """What was decided about its rows, shops and owners since it was built."""
    found = []
    fixed = [row.id for row in rows if row.id in now.corrections]
    if fixed:
        found.append(f"có quan sát đã được đính chính sau khi lập: {', '.join(fixed[:5])}")
    wrong = [
        row.id
        for row in rows
        if row.id in now.reviews and now.reviews[row.id][-1].verdict is Verdict.MISMATCH
    ]
    if wrong:
        found.append(f"có quan sát kiểm tra không khớp: {', '.join(wrong[:5])}")
    owner_then = {e.observation_id: e.owner_group_id for e in release.evidence}
    owner_now = {s: counting_owner(s, now, release.rules).id for s in {r.source_id for r in rows}}
    moved = sorted({r.source_id for r in rows if owner_now[r.source_id] != owner_then[r.id]})
    if moved:
        found.append(f"nơi bán đã đổi chủ sở hữu, hãy lập bản mới: {', '.join(moved[:5])}")
    closed = _closed_sources(release, rows, now)
    if closed:
        found.append(f"nguồn không còn được duyệt cho phạm vi này: {', '.join(closed[:5])}")
    if foreign := _other_pages(rows, now):
        found.append(f"có quan sát không đọc từ trang của nơi bán: {', '.join(foreign[:5])}")
    if few := _few_owners(release, rows, now):
        found.append(
            f"không còn đủ {POLICY.min_groups} chủ sở hữu đã xác minh cho: {', '.join(few[:5])}"
        )
    return found


def _leaking(now: LedgerState) -> list[str]:
    return ["có dấu hiệu một chủ ở cả hai tập: xem báo cáo chất lượng"] if leaks(now) else []


def _early(release: Release, today: str) -> list[str]:
    return ["ngày tính ở tương lai"] if release.rules.as_of > today else []


def _fit_to_judge(
    rows: Iterable[Observation], state: LedgerState, lock: VerificationLock, rules: ReleaseRules
) -> list[Observation]:
    """New to everyone: hidden until now, seen on or after the day of the lock, still valid, and
    from the site of a shop whose use was approved. A price that may not be used judges nothing.

    Nor does a promotion judge usual prices, and a shop whose owner nobody verified may belong to
    the owner of a calibration shop. How old the price is plays no part: it judges the release as
    of the days after the lock, not today's prices.
    """

    def settled(row: Observation) -> bool:
        based = state.decisions[row.source_id][-1][1].basis is not RightsBasis.NONE
        usable = not row.promo and not state.rejected(row.id)
        return based and state.owner_of(row.source_id).verified and usable

    return [
        row
        for row in rows
        if row.role is Role.VERIFICATION
        and not visible(row, state)
        and row.id not in state.corrections
        and state.owner_of(row.source_id).role is Role.VERIFICATION
        and row.observed_date >= lock.locked_on
        and state.own_page(row)
        and state.rights_of(row.source_id)[0] is RightsStatus.APPROVED
        and (rules.older or settled(row))
    ]


def _published(state: LedgerState) -> list[str]:
    """Releases in force, the newest last."""
    found: list[str] = []
    for _, decision in state.release_decisions:
        if decision.action is not ReleaseAction.APPROVE and decision.release_id in found:
            found.remove(decision.release_id)
        if decision.action is ReleaseAction.PUBLISH:
            found.append(decision.release_id)
    return found


_BETWEEN = r"[\s._/()·•\-‐-―−]"
_WIDE = r"[\s._/()·•\-‐-―−,:]+"  # also what stands between two different numbers
_PERSON = re.compile(
    rf"(?<!\d)(?:\d{{12}}|\d{{3}}(?:{_WIDE}\d{{3}}){{3}}|\d{{4}}(?:{_BETWEEN}+\d{{4}}){{2}})(?!\d)"
    # However it is divided, when no other number stands beside it.
    rf"|(?<![\d+])(?<!\d{_BETWEEN})\d(?:{_BETWEEN}*\d){{11}}(?!{_BETWEEN}*\d)"
)
_ADDRESS = re.compile(r"https?://\S+")


def _refuse_personal(*texts: str) -> None:
    """Twelve digits identify a person. What is written here can never be taken out again."""
    if any(_PERSON.search(_ADDRESS.sub("", flat(text))) for text in texts):
        raise ValidationError(
            "evidence",
            "có số 12 chữ số, giống số định danh cá nhân; sổ không xóa được nên bỏ số đó",
        )


def _same_owner(state: LedgerState, group: OwnerGroup, wanted: Sequence[str]) -> list[str]:
    """Other identifiers in use that would stand for the same company, by the very rule the
    ledger is read with, once these shops belong to this owner.

    Two sellers on one marketplace are taken for one too: that asks for the owner's decision."""
    moved = {source: (*state.owners[source], group.id) for source in wanted}
    after = replace(
        state, groups={**state.groups, group.id: group}, owners={**state.owners, **moved}
    )
    return after.twins_of(group.id)


def _splits(state: LedgerState, group_id: str, wanted: Sequence[str]) -> list[str]:
    """These shops, when they would make one owner more: each leaves a verified owner that keeps
    other shops, and nobody is at the new one yet. Only to tell it early: such an owner is counted
    as the one its shops came from, however it was written."""
    staying = {state.owner_of(source).id for source in state.sources if source not in wanted}
    before = [state.owner_of(source) for source in wanted]
    more = all(owner.verified and owner.id in staying for owner in before)
    return list(wanted) if more and group_id not in staying else []


def _need_sources(state: LedgerState, wanted: Iterable[str]) -> None:
    missing = [source for source in wanted if source not in state.sources]
    if missing:
        raise NotFoundError(f"không có nơi bán: {', '.join(missing)}")
