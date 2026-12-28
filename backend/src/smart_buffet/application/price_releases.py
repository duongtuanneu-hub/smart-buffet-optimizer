"""Price releases: built from observations, checked, approved by the owner, published, revoked.

A release is a snapshot. Rebuilding it from the ledger as it was then must give the same content.
"""

from __future__ import annotations

import json
import random
from collections.abc import Iterable
from dataclasses import dataclass

from smart_buffet.application.ledger_ports import (
    Changes,
    KnownObservations,
    LedgerState,
    PriceLedgerRepository,
)
from smart_buffet.application.ledger_quality import exclusions, leaks, rights_allow, visible
from smart_buffet.domain.errors import ConflictError, NotFoundError, ValidationError
from smart_buffet.domain.price_ledger import (
    RULE_VERSION,
    Exclusion,
    Observation,
    OwnerGroup,
    OwnerStatus,
    Release,
    ReleaseAction,
    ReleaseDecision,
    ReleaseEvidence,
    ReleaseKind,
    ReleasePrice,
    ReleaseRules,
    Review,
    RightsDecision,
    RightsScope,
    RightsStatus,
    Role,
    RoleBasis,
    TermsFinding,
    Verdict,
    VerificationLock,
    VerificationOpening,
    content_hash,
    dataset_fingerprint,
    fingerprint,
    price_of,
    release_of,
)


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


@dataclass(frozen=True)
class Trace:
    spec_id: str
    label: str
    price: ReleasePrice | None
    lines: tuple[TraceLine, ...]
    dishes: tuple[str, ...]


class PriceReleases:
    def __init__(self, ledger: PriceLedgerRepository) -> None:
        self._ledger = ledger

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
        state = self._ledger.state(as_of_event)
        if not state.event:
            raise ConflictError("sổ giá chưa có dữ liệu")
        prices, evidence = [], list[ReleaseEvidence]()
        for spec_id in state.specs:
            rows = self._ledger.observations(state.event, spec_id=spec_id)
            counted = [
                (row, state.owner_of(row.source_id))
                for row, why in _judged(rows, state, rules)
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
        if stored.rule_version != RULE_VERSION:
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
        judged = list(_judged(rows, state, rules))
        opened = self._opened(state)
        if release:
            price = next(p for p in release.prices if p.spec_id == spec_id)
        else:
            counted = [(row, state.owner_of(row.source_id)) for row, why in judged if not why]
            price = price_of(spec_id, counted, rules)[0]
        return Trace(
            spec_id,
            state.specs[spec_id].label,
            price,
            tuple(
                TraceLine(
                    row,
                    state.sources[row.source_id].name,
                    state.owner_of(row.source_id),
                    state.rights_of(row.source_id)[0],
                    not why,
                    tuple(reason.value for reason in why),
                    c.replacement_id if (c := state.corrections.get(row.id)) else None,
                    visible(row, state) or row.id in opened,
                )
                for row, why in judged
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
            locked = state.locks[opening.lock_id][0]
            shown |= {
                row.id
                for row in self._ledger.observations(event, after=max(previous, locked))
                if row.role is Role.VERIFICATION
            }
            previous = event
        return frozenset(shown)

    # -- The owner's decisions -----------------------------------------------------------------

    def decide_rights(
        self,
        source_ids: Iterable[str],
        status: RightsStatus,
        scope: RightsScope,
        evidence: str,
        actor: str,
    ) -> int:
        """One decision for a batch of sources."""
        wanted = tuple(dict.fromkeys(source_ids))
        if not evidence.strip():
            raise ValidationError("evidence", "cần ghi căn cứ")
        if status not in (RightsStatus.APPROVED, RightsStatus.RESTRICTED):
            raise ValidationError("status", "chỉ duyệt hoặc hạn chế")
        if (status is RightsStatus.APPROVED) == (scope is RightsScope.NONE):
            raise ValidationError("scope", "duyệt thì cần phạm vi, hạn chế thì không")

        def change(state: LedgerState, known: KnownObservations) -> Changes:
            _need_sources(state, wanted)
            if status is RightsStatus.APPROVED:
                unchecked = [s for s in wanted if not state.checks.get(s)]
                if unchecked:
                    raise ConflictError(f"chưa kiểm tra điều khoản: {', '.join(unchecked)}")
            return Changes(
                decisions=tuple(RightsDecision(s, status, scope, evidence) for s in wanted)
            )

        return self._must(self._ledger.append("rights", actor, evidence, change))

    def join_owner(
        self, source_ids: Iterable[str], group_id: str, name: str, evidence: str, actor: str
    ) -> OwnerGroup:
        """Record who really stands behind these shops.

        When they were on both sides, the owner becomes calibration: prices already used to choose
        a number can never judge it. Its old verification rows then stop counting.
        """
        wanted = tuple(dict.fromkeys(source_ids))
        if not wanted or not group_id.strip() or not evidence.strip():
            raise ValidationError("evidence", "cần nơi bán, mã chủ sở hữu và căn cứ")
        made: list[OwnerGroup] = []

        def change(state: LedgerState, known: KnownObservations) -> Changes:
            _need_sources(state, wanted)
            existing = state.groups.get(group_id)
            if existing and existing.status is not OwnerStatus.CONFIRMED:
                raise ConflictError("mã này là nhóm tạm của một nơi bán, hãy chọn mã khác")
            roles = {state.owner_of(s).role for s in wanted}
            if existing:
                if existing.role is Role.VERIFICATION and Role.CALIBRATION in roles:
                    raise ConflictError("chủ này đang ở tập kiểm chứng; hãy tạo mã mới cho tất cả")
                made.append(existing)
                return Changes(owners=tuple((s, group_id) for s in wanted))
            role = Role.CALIBRATION if Role.CALIBRATION in roles else Role.VERIFICATION
            group = OwnerGroup(
                group_id, name or group_id, OwnerStatus.CONFIRMED, role, RoleBasis.JOINED, evidence
            )
            made.append(group)
            return Changes(groups=(group,), owners=tuple((s, group_id) for s in wanted))

        self._ledger.append("owner", actor, evidence, change)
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

    def review(self, observation_id: str, verdict: Verdict, note: str, actor: str) -> int:
        self._ledger.observation(observation_id)  # raises when there is none

        def change(state: LedgerState, known: KnownObservations) -> Changes:
            return Changes(reviews=(Review(observation_id, verdict, actor, note),))

        return self._must(self._ledger.append("review", actor, note or verdict.value, change))

    # -- Publishing ----------------------------------------------------------------------------

    def blockers(self, release_id: str) -> list[str]:
        """What stands between a release and its publication, apart from the owner's approval."""
        release = self._ledger.release(release_id)
        return self._blockers(release, self._ledger.state())

    def _blockers(self, release: Release, now: LedgerState) -> list[str]:
        rules, found = release.rules, []
        if release.kind is ReleaseKind.SIMULATION:
            found.append("đây là bản mô phỏng, giả định quyền sử dụng chưa có")
        if rules.min_groups is None:
            found.append("chưa chốt số chủ sở hữu tối thiểu cho mỗi giá")
        if rules.max_age_days is None:
            found.append("chưa chốt thời hạn của giá")
        if not any(price.price_per_kg for price in release.prices):
            found.append("không có giá nào")
        used = {row.observation_id for row in release.evidence}
        fixed = sorted(used & now.corrections.keys())
        if fixed:
            found.append(f"có quan sát đã được đính chính sau khi lập: {', '.join(fixed[:5])}")
        wrong = sorted(
            i for i in used if i in now.reviews and now.reviews[i][-1].verdict is Verdict.MISMATCH
        )
        if wrong:
            found.append(f"có quan sát kiểm tra không khớp: {', '.join(wrong[:5])}")
        rows = self._ledger.observations(release.ledger_event)
        sources = {row.source_id for row in rows if row.id in used}
        closed = sorted(s for s in sources if not rights_allow(s, now, rules))
        if closed:
            found.append(f"nguồn không còn được duyệt cho phạm vi này: {', '.join(closed[:5])}")
        if leaks(now):
            found.append("có dấu hiệu một chủ ở cả hai tập: xem báo cáo chất lượng")
        if not self.reproduces(release.id):
            found.append("lập lại không cho cùng nội dung")
        return found

    def decide(self, release_id: str, action: ReleaseAction, note: str, actor: str) -> int:
        """Approve, publish or revoke. The approval is for this exact content."""
        if not note.strip():
            raise ValidationError("note", "cần ghi lý do hoặc căn cứ")
        release = self._ledger.release(release_id)

        def change(state: LedgerState, known: KnownObservations) -> Changes:
            if action is ReleaseAction.REVOKE:
                if release_id not in _published(state):
                    raise ConflictError("bản giá này đang không được phát hành")
            elif blocked := self._blockers(release, state):
                raise ConflictError("BLOCKED: " + "; ".join(blocked))
            decision = ReleaseDecision(release_id, action, release.content_hash, note)
            return Changes(release_decisions=(decision,))

        return self._must(self._ledger.append(action.value, actor, note, change))

    def active(self) -> str | None:
        """The release in force: the latest published one that was not revoked."""
        published = _published(self._ledger.state())
        return published[-1] if published else None

    # -- Verification --------------------------------------------------------------------------

    def lock(self, release_id: str, metrics: str, actor: str) -> VerificationLock:
        """Fix the release, its rules and the measures before any price of the new set is seen."""
        release = self._ledger.release(release_id)
        try:
            wanted = json.loads(metrics)
        except ValueError as error:
            raise ValidationError("metrics", "phải là JSON") from error
        if not isinstance(wanted, dict) or not wanted:
            raise ValidationError("metrics", "cần ít nhất một chỉ số và ngưỡng của nó")
        if not self.reproduces(release_id):
            raise ConflictError("bản giá không lập lại được nên không khóa được")
        text = json.dumps(wanted, ensure_ascii=False, sort_keys=True)
        name = f"lock-{fingerprint([release.content_hash, text])[:10]}"
        lock = VerificationLock(name, release_id, release.content_hash, release.dataset_hash, text)

        def change(state: LedgerState, known: KnownObservations) -> Changes:
            return Changes() if name in state.locks else Changes(locks=(lock,))

        self._ledger.append("lock_verification", actor, release_id, change)
        return lock

    def open_verification(self, lock_id: str, reason: str, actor: str) -> tuple[Observation, ...]:
        """Show the verification prices recorded since the lock, once. The opening is on record."""
        shown: list[Observation] = []

        def change(state: LedgerState, known: KnownObservations) -> Changes:
            if lock_id not in state.locks:
                raise NotFoundError("lock not found")
            locked, lock = state.locks[lock_id]
            if any(opening.lock_id == lock_id for _, opening in state.openings):
                raise ConflictError("khóa này đã mở một lần; lần kiểm chứng sau cần tập mới")
            if leaks(state):
                raise ConflictError("BLOCKED: có dấu hiệu một chủ ở cả hai tập")
            if self._ledger.release(lock.release_id).content_hash != lock.content_hash or (
                not self.reproduces(lock.release_id)
            ):
                raise ConflictError("BLOCKED: dữ liệu hoặc quy tắc đã đổi sau khi khóa")
            previous = max((event for event, _ in state.openings), default=0)
            shown.extend(
                row
                for row in self._ledger.observations(state.event, after=max(locked, previous))
                if row.role is Role.VERIFICATION and not visible(row, state)
            )
            if not shown:
                raise ConflictError("BLOCKED: chưa có quan sát kiểm chứng nào ghi sau khi khóa")
            return Changes(openings=(VerificationOpening(lock_id, len(shown), reason),))

        if not reason.strip():
            raise ValidationError("reason", "cần ghi lý do mở")
        self._ledger.append("open_verification", actor, reason, change)
        return tuple(shown)

    @staticmethod
    def _must(event: int | None) -> int:
        assert event is not None
        return event


def _judged(
    rows: Iterable[Observation], state: LedgerState, rules: ReleaseRules
) -> Iterable[tuple[Observation, list[Exclusion]]]:
    """Each row with its reasons. Of identical rows that pass, only the first counts."""
    seen = set[str]()
    for row in rows:
        why = exclusions(row, state, rules)
        if not why:
            if row.duplicate_key in seen:
                why = [Exclusion.DUPLICATE]
            seen.add(row.duplicate_key)
        yield row, why


def _published(state: LedgerState) -> list[str]:
    """Releases in force, the newest last."""
    found: list[str] = []
    for _, decision in state.release_decisions:
        if decision.action is not ReleaseAction.APPROVE and decision.release_id in found:
            found.remove(decision.release_id)
        if decision.action is ReleaseAction.PUBLISH:
            found.append(decision.release_id)
    return found


def _need_sources(state: LedgerState, wanted: Iterable[str]) -> None:
    missing = [source for source in wanted if source not in state.sources]
    if missing:
        raise NotFoundError(f"không có nơi bán: {', '.join(missing)}")
