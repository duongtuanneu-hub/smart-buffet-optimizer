"""Adding observations and what they refer to: all of a batch or nothing.

A value that cannot be read stops the import. A value that is merely poor is stored as it is and
reported, because leaving out awkward prices would make the rest look better than it is.
"""

from __future__ import annotations

from collections.abc import Callable, Collection, Iterable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from typing import Any

from smart_buffet.application.ledger_ports import (
    Changes,
    KnownObservations,
    LedgerState,
    PriceLedgerRepository,
)
from smart_buffet.application.ledger_quality import Issue, Level, record_issues, set_issues
from smart_buffet.domain.errors import ConflictError, ValidationError
from smart_buffet.domain.price_ledger import (
    Correction,
    DishIngredient,
    Ingredient,
    IngredientSpec,
    MenuDish,
    Observation,
    OwnerGroup,
    OwnerStatus,
    RightsCheck,
    Role,
    RoleBasis,
    Source,
    content_hash,
    role_by_hash,
)


@dataclass(frozen=True)
class ImportBatch:
    """A manifest and its files, already parsed. `issues` holds what could not be read."""

    name: str
    ingredients: tuple[Ingredient, ...] = ()
    specs: tuple[IngredientSpec, ...] = ()
    restaurants: tuple[tuple[str, str], ...] = ()
    dishes: tuple[MenuDish, ...] = ()
    dish_ingredients: tuple[DishIngredient, ...] = ()
    sources: tuple[Source, ...] = ()
    checks: tuple[RightsCheck, ...] = ()
    observations: tuple[Observation, ...] = ()  # the role is set here only for a legacy split
    legacy_roles: bool = False
    verification_share: float | None = None  # for new sources whose role a hash decides
    issues: tuple[Issue, ...] = ()


@dataclass
class ImportReport:
    name: str
    dry_run: bool
    event: int | None = None
    added: dict[str, int] = field(default_factory=dict)
    unchanged: int = 0
    issues: list[Issue] = field(default_factory=list)

    @property
    def errors(self) -> list[Issue]:
        return [issue for issue in self.issues if issue.level is Level.ERROR]


class PriceImporter:
    def __init__(self, ledger: PriceLedgerRepository, today: Callable[[], str]) -> None:
        self._ledger = ledger
        self._today = today

    def run(self, batch: ImportBatch, actor: str, *, dry_run: bool = False) -> ImportReport:
        """Nothing is stored when the report has an error."""
        report = ImportReport(batch.name, dry_run, issues=list(batch.issues))

        def change(state: LedgerState, known: KnownObservations) -> Changes:
            changes = self._changes(state, known, batch, report)
            if report.errors:
                return Changes()
            report.added = {
                name: len(rows) for name, rows in vars(changes).items() if rows and name != "owners"
            }
            return changes

        report.event = self._ledger.append("import", actor, batch.name, change, dry_run=dry_run)
        return report

    def correct(
        self, observation_id: str, replacement: Observation | None, reason: str, actor: str
    ) -> int:
        """The old row stays and keeps its place in older releases."""
        if not reason.strip():
            raise ValidationError("reason", "cần ghi lý do")

        def change(state: LedgerState, known: KnownObservations) -> Changes:
            if known.content_hash(observation_id) is None:
                raise ValidationError("observation_id", "không có quan sát này")
            if observation_id in state.corrections:
                raise ConflictError("quan sát này đã được đính chính, hãy sửa bản thay thế")
            if replacement is None:
                return Changes(corrections=(Correction(observation_id, None, reason),))
            if known.content_hash(replacement.id) is not None:
                raise ConflictError("mã của bản thay thế đã được dùng")
            _refuse_unknown(state, replacement)
            new = replace(replacement, role=state.owner_of(replacement.source_id).role)
            old = self._ledger.observation(observation_id)
            if new.source_id != old.source_id:
                raise ValidationError("source_id", "bản thay thế phải cùng nơi bán")
            wrong = [i for i in record_issues(new, None, self._today()) if i.level is Level.ERROR]
            if wrong:
                raise ValidationError(wrong[0].code, wrong[0].message)
            return Changes(
                observations=(new,), corrections=(Correction(observation_id, new.id, reason),)
            )

        event = self._ledger.append("correction", actor, reason, change)
        assert event is not None
        return event

    # -- One batch -----------------------------------------------------------------------------

    def _changes(
        self,
        state: LedgerState,
        known: KnownObservations,
        batch: ImportBatch,
        report: ImportReport,
    ) -> Changes:
        def error(code: str, where: str, message: str) -> None:
            report.issues.append(Issue(Level.ERROR, code, where, message))

        def new(kind: str, rows: Iterable[Any], stored: Mapping[str, Any]) -> tuple[Any, ...]:
            """Rows with an unknown identifier. A known one must say the same as before."""
            found: dict[str, Any] = {}
            for row in rows:
                before = found.get(row.id, stored.get(row.id))
                if before is None:
                    found[row.id] = row
                elif before != row:
                    error("changed", f"{kind} {row.id}", "đã có với nội dung khác; hãy dùng mã mới")
            return tuple(found.values())

        sources = new("nơi bán", batch.sources, state.sources)
        groups = self._groups(sources, batch, error)
        after = _with(
            state,
            ingredients=new("nguyên liệu", batch.ingredients, state.ingredients),
            specs=new("quy cách", batch.specs, state.specs),
            dishes=new("món", batch.dishes, state.dishes),
            sources=sources,
            groups=groups,
        )
        restaurants: dict[str, str] = {}
        for restaurant_id, name in batch.restaurants:
            before = state.restaurants.get(restaurant_id, restaurants.get(restaurant_id))
            if before is None:
                restaurants[restaurant_id] = name
            elif before != name:
                error("changed", f"nhà hàng {restaurant_id}", "đã có với tên khác")
        links = self._links(state, batch, error)
        new_sources = {source.id for source in sources}
        observations = self._observations(after, known, batch, report, new_sources, error)
        checks = []
        for check in batch.checks:
            stored = {content_hash(old) for _, old in state.checks.get(check.source_id, ())}
            if check.source_id not in after.sources:
                error("unknown_source", check.source_id, "nơi bán chưa được khai báo")
            elif content_hash(check) not in stored:
                checks.append(check)
        return Changes(
            ingredients=tuple(i for i in batch.ingredients if i.id not in state.ingredients),
            specs=tuple(s for s in batch.specs if s.id not in state.specs),
            restaurants=tuple(restaurants.items()),
            dishes=tuple(d for d in batch.dishes if d.id not in state.dishes),
            dish_ingredients=links,
            groups=groups,
            sources=sources,
            owners=tuple((source.id, source.id) for source in sources),
            checks=tuple(checks),
            observations=observations,
        )

    def _groups(
        self, sources: Sequence[Source], batch: ImportBatch, error: Callable[[str, str, str], None]
    ) -> tuple[OwnerGroup, ...]:
        """Each new shop is its own owner until somebody checks who stands behind it."""
        legacy: dict[str, set[Role]] = {}
        for row in batch.observations:
            legacy.setdefault(row.source_id, set()).add(row.role)
        groups = []
        for source in sources:
            if batch.legacy_roles:
                roles = legacy.get(source.id, {Role.CALIBRATION})
                if len(roles) > 1:
                    error("leak", source.id, "nơi bán có ở cả tập hiệu chỉnh và tập kiểm chứng")
                role, basis = min(roles), RoleBasis.LEGACY
            elif batch.verification_share is None:
                error("no_role", source.id, "nơi bán mới cần verification_share để gán vai trò")
                continue
            else:
                role, basis = role_by_hash(source.id, batch.verification_share), RoleBasis.HASH
            groups.append(OwnerGroup(source.id, source.name, OwnerStatus.ASSUMED, role, basis, ""))
        return tuple(groups)

    def _links(
        self, state: LedgerState, batch: ImportBatch, error: Callable[[str, str, str], None]
    ) -> tuple[DishIngredient, ...]:
        def key(link: DishIngredient) -> tuple[str, str, str]:
            return link.dish_id, link.ingredient_id, link.state

        stored = {key(link): link for link in state.dish_ingredients}
        found: dict[tuple[str, str, str], DishIngredient] = {}
        for link in batch.dish_ingredients:
            before = found.get(key(link), stored.get(key(link)))
            if before is None:
                found[key(link)] = link
            elif before != link:
                error("changed", f"món {link.dish_id}", "nguyên liệu đã có với quy cách khác")
        return tuple(found.values())

    def _observations(
        self,
        state: LedgerState,
        known: KnownObservations,
        batch: ImportBatch,
        report: ImportReport,
        new_sources: Collection[str],
        error: Callable[[str, str, str], None],
    ) -> tuple[Observation, ...]:
        today, found = self._today(), dict[str, Observation]()
        keys: dict[str, str] = {}
        for row in batch.observations:
            try:
                _refuse_unknown(state, row)
            except ValidationError as problem:
                error(problem.field, row.id, problem.message)
                continue
            stored = known.content_hash(row.id)
            if stored is None and row.id in found:
                stored = content_hash(found[row.id])
            if stored is not None:
                # The role may have changed since, with the owner; the record itself may not.
                if stored not in {content_hash(replace(row, role=role)) for role in Role}:
                    error("changed", row.id, "mã đã có với nội dung khác; hãy dùng lệnh correct")
                report.unchanged += 1
                continue
            role = state.owner_of(row.source_id).role
            if batch.legacy_roles and row.role is not role:
                error("leak", row.id, "vai trò trong file khác vai trò đã ghi của nơi bán")
            if not batch.legacy_roles and row.source_id in new_sources:
                error("role_first", row.id, "nhập nơi bán trước, rồi mới nhập giá của nó")
            row = replace(row, role=role)
            key = row.duplicate_key
            twin = keys.get(key) or known.with_duplicate_key(key)
            if twin:
                message = f"trùng với {twin}; vẫn lưu, chỉ tính một lần"
                report.issues.append(Issue(Level.WARNING, "duplicate", row.id, message))
            keys.setdefault(key, row.id)
            found[row.id] = row
            spec = state.specs.get(row.spec_id) if row.spec_id else None
            report.issues += record_issues(row, spec, today, state.sources[row.source_id].host)
        report.issues += set_issues(found.values(), state)
        return tuple(found.values())


def _refuse_unknown(state: LedgerState, row: Observation) -> None:
    if row.source_id not in state.sources:
        raise ValidationError("unknown_source", "nơi bán chưa được khai báo")
    if row.ingredient_id not in state.ingredients:
        raise ValidationError("unknown_ingredient", "nguyên liệu chưa được khai báo")
    if row.spec_id is not None:
        spec = state.specs.get(row.spec_id)
        if spec is None or spec.ingredient_id != row.ingredient_id:
            raise ValidationError("unknown_spec", "quy cách không có hoặc thuộc nguyên liệu khác")


def _with(state: LedgerState, **new: Sequence[Any]) -> LedgerState:
    """The state as it will be once the new records are in."""
    merged: dict[str, Any] = {
        name: {**getattr(state, name), **{r.id: r for r in rows}} for name, rows in new.items()
    }
    owners = {**state.owners, **{source.id: (source.id,) for source in new["sources"]}}
    return replace(state, owners=owners, **merged)
