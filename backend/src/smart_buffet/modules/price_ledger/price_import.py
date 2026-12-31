"""Adding observations and what they refer to: all of a batch or nothing.

A value that cannot be read stops the import. A value that is merely poor is stored as it is and
reported, because leaving out awkward prices would make the rest look better than it is.
"""

from __future__ import annotations

from collections.abc import Callable, Collection, Iterable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from typing import Any

from smart_buffet.modules.price_ledger.ledger_ports import (
    Changes,
    KnownObservations,
    LedgerState,
    PriceLedgerRepository,
)
from smart_buffet.modules.price_ledger.ledger_quality import (
    Issue,
    Level,
    record_issues,
    seen_before,
    set_issues,
    visible,
)
from smart_buffet.modules.price_ledger.models import (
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
    is_day,
    role_by_hash,
)
from smart_buffet.shared.errors import ConflictError, ValidationError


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


@dataclass(frozen=True)
class Settled:
    """What a correction or a review of one row did to others."""

    event: int
    copies: tuple[str, ...] = ()  # the same record under other identifiers, treated alike
    alike: tuple[str, ...] = ()  # the same price, read differently: somebody has to look
    hidden: bool = False  # a verification price: nothing is said about others like it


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
    ) -> Settled:
        """The old row stays and keeps its place in older releases."""
        if not reason.strip():
            raise ValidationError("reason", "cần ghi lý do")
        done: list[Settled] = []

        def change(state: LedgerState, known: KnownObservations) -> Changes:
            old = known.stored(observation_id)
            if old is None:
                raise ValidationError("observation_id", "không có quan sát này")
            if observation_id in state.corrections:
                raise ConflictError("quan sát này đã được đính chính, hãy sửa bản thay thế")
            # Copies of the same record are just as wrong, and one of them would count instead.
            shown = visible(old, state)
            same, alike = twins_of(state, known, old) if shown else ((), ())
            done.append(Settled(0, same, alike, not shown))
            copies = tuple(
                Correction(twin, None, f"{reason} (trùng với {observation_id})") for twin in same
            )
            if replacement is None:
                return Changes(corrections=(Correction(observation_id, None, reason), *copies))
            if known.stored(replacement.id) is not None:
                raise ConflictError("mã của bản thay thế đã được dùng")
            _refuse_unknown(state, replacement)
            new = replace(replacement, role=state.owner_of(replacement.source_id).role)
            if new.source_id != old.source_id:
                raise ValidationError("source_id", "bản thay thế phải cùng nơi bán")
            if new.role is not old.role:
                raise ConflictError(
                    "nơi bán đã đổi vai trò; giá cũ chỉ rút lại được, không thay bằng dòng mới"
                )
            issues = record_issues(new, None, self._today(), state.sites[new.source_id])
            wrong = [i for i in issues if i.level is Level.ERROR]
            if wrong:
                raise ValidationError(wrong[0].code, wrong[0].message)
            if refused := _comes_back(state, known, new, gone=(observation_id, *same)):
                raise ConflictError(refused.message)
            if not state.own_page(new):  # stored, it would silently count for nothing
                raise ConflictError(
                    "bản thay thế không đọc từ trang đã khai của nơi bán; hãy rút dòng này,"
                    " rồi nhập giá dưới nơi bán có đúng trang đó"
                )
            return Changes(
                observations=(new,),
                corrections=(Correction(observation_id, new.id, reason), *copies),
            )

        event = self._ledger.append("correction", actor, reason, change)
        assert event is not None
        return replace(done[-1], event=event)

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
                if not row.id.strip() or not getattr(row, "name", "x").strip():
                    error("empty", f"{kind} {row.id}".strip(), "mã và tên không được để trống")
                elif before is None:
                    found[row.id] = row
                elif before != row:
                    error("changed", f"{kind} {row.id}", "đã có với nội dung khác; hãy dùng mã mới")
            return tuple(found.values())

        sources = new("nơi bán", batch.sources, state.sources)
        for source in sources:
            if not source.site:
                message = "chưa ghi trang web hợp lệ, nên giá của nơi bán này không được tính"
                report.issues.append(Issue(Level.WARNING, "no_host", source.id, message))
        groups = self._groups(state, sources, batch, error)
        ingredients = new("nguyên liệu", batch.ingredients, state.ingredients)
        specs = new("quy cách", batch.specs, state.specs)
        dishes = new("món", batch.dishes, state.dishes)
        after = _with(
            state,
            ingredients=ingredients,
            specs=specs,
            dishes=dishes,
            sources=sources,
            groups=groups,
        )
        by_host: dict[str, set[Role]] = {}
        for source in after.sources.values():
            if after.owners.get(source.id, ("",))[-1] in after.groups:
                by_host.setdefault(source.site, set()).add(after.owner_of(source.id).role)
        for source in sources:
            if source.site and len(by_host.get(source.site, ())) > 1:
                message = f"{source.host} có nơi bán ở cả hai tập; có giá là bị coi là rò rỉ"
                report.issues.append(Issue(Level.WARNING, "shared_host", source.id, message))
        for spec in specs:
            if spec.ingredient_id not in after.ingredients:
                error("unknown_ingredient", spec.id, "nguyên liệu chưa được khai báo")
        restaurants: dict[str, str] = {}
        for restaurant_id, name in batch.restaurants:
            before = state.restaurants.get(restaurant_id, restaurants.get(restaurant_id))
            if not restaurant_id.strip() or not name.strip():
                error("empty", f"nhà hàng {restaurant_id}", "mã và tên không được để trống")
            elif before is None:
                restaurants[restaurant_id] = name
            elif before != name:
                error("changed", f"nhà hàng {restaurant_id}", "đã có với tên khác")
        for dish in dishes:
            if dish.restaurant_id not in {**state.restaurants, **restaurants}:
                error("unknown_restaurant", dish.id, "nhà hàng chưa được khai báo")
        links = self._links(after, batch, error)
        new_sources = {source.id for source in sources}
        observations = self._observations(after, known, batch, report, new_sources, error)
        return Changes(
            ingredients=ingredients,
            specs=specs,
            restaurants=tuple(restaurants.items()),
            dishes=dishes,
            dish_ingredients=links,
            groups=groups,
            sources=sources,
            owners=tuple((source.id, source.id) for source in sources),
            checks=self._checks(after, batch, report, error),
            observations=observations,
        )

    def _checks(
        self,
        state: LedgerState,
        batch: ImportBatch,
        report: ImportReport,
        error: Callable[[str, str, str], None],
    ) -> tuple[RightsCheck, ...]:
        """Only what is news compared with the latest check of the shop."""
        found: dict[str, RightsCheck] = {}
        for check in batch.checks:
            latest = state.latest_check(check.source_id)
            if check.source_id not in state.sources:
                error("unknown_source", check.source_id, "nơi bán chưa được khai báo")
            elif not is_day(check.checked_date):  # without a day nobody knows which check is newer
                error("checked_date", check.source_id, "cần ngày kiểm tra có thật")
            elif check.checked_date > self._today():
                error("checked_date", check.source_id, "ngày kiểm tra ở tương lai")
            elif found.get(check.source_id, check) != check:
                error("changed", check.source_id, "một file có hai kết quả kiểm tra khác nhau")
            elif latest and check.checked_date < latest.checked_date:
                message = "lần kiểm tra điều khoản này cũ hơn lần đã ghi, nên bỏ qua"
                report.issues.append(Issue(Level.WARNING, "old_check", check.source_id, message))
            elif check != latest:
                found[check.source_id] = check
        return tuple(found.values())

    def _groups(
        self,
        state: LedgerState,
        sources: Sequence[Source],
        batch: ImportBatch,
        error: Callable[[str, str, str], None],
    ) -> tuple[OwnerGroup, ...]:
        """Each new shop is its own owner until somebody checks who stands behind it."""
        legacy: dict[str, set[Role]] = {}
        for row in batch.observations:
            legacy.setdefault(row.source_id, set()).add(row.role)
        groups = []
        for source in sources:
            if source.id in state.groups:
                error("owner_id", source.id, "mã này đã là mã một chủ sở hữu; hãy đặt mã khác")
                continue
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
            spec = state.specs.get(link.spec_id) if link.spec_id else None
            if link.dish_id not in state.dishes or link.ingredient_id not in state.ingredients:
                error("unknown_link", f"món {link.dish_id}", "món hoặc nguyên liệu chưa khai báo")
            elif link.spec_id and (spec is None or spec.ingredient_id != link.ingredient_id):
                error(
                    "unknown_spec", f"món {link.dish_id}", "quy cách không có hoặc khác nguyên liệu"
                )
            elif link.state not in ("raw", "precooked"):
                error("state", f"món {link.dish_id}", "trạng thái phải là raw hoặc precooked")
            elif before is None:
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
        keys: dict[str, tuple[str, ...]] = {}
        for row in batch.observations:
            try:
                _refuse_unknown(state, row)
            except ValidationError as problem:
                error(problem.field, row.id, problem.message)
                continue
            before = found.get(row.id) or known.stored(row.id)
            if before is not None:
                if not visible(before, state):
                    # Saying whether it differs would let somebody guess a hidden price.
                    message = "mã đã có, giữ bản đã ghi; không so nội dung vì giá chưa được mở"
                    report.issues.append(Issue(Level.WARNING, "kept_hidden", row.id, message))
                # The role may have changed since, with the owner; the record itself may not.
                elif before != replace(row, role=before.role):
                    error("changed", row.id, "mã đã có với nội dung khác; hãy dùng lệnh correct")
                report.unchanged += 1
                continue
            role = state.owner_of(row.source_id).role
            if batch.legacy_roles and row.role is not role:
                error("leak", row.id, "vai trò trong file khác vai trò đã ghi của nơi bán")
            if not batch.legacy_roles and row.source_id in new_sources:
                error("role_first", row.id, "nhập nơi bán trước, rồi mới nhập giá của nó")
            elif row.source_id not in new_sources and (
                role is Role.VERIFICATION and seen_before(row.source_id, state)
            ):
                error("closed_set", row.id, "tập kiểm chứng cũ đã xem giá, không nhận thêm giá")
            row = replace(row, role=role)
            if refused := _comes_back(state, known, row):
                report.issues.append(refused)
                continue
            if visible(row, state):
                key = row.duplicate_key
                twins = (*keys.get(key, ()), *known.with_duplicate_key(key))
                rejected = [twin for twin in twins if state.rejected(twin)]
                if rejected and len(rejected) == len(twins):
                    message = f"cùng giá với {rejected[0]}, dòng đã bị rút hoặc thấy không khớp"
                    report.issues.append(Issue(Level.WARNING, "like_rejected", row.id, message))
                elif twins:
                    message = f"trùng với {twins[0]}; vẫn lưu, chỉ tính một lần"
                    report.issues.append(Issue(Level.WARNING, "duplicate", row.id, message))
                keys.setdefault(key, (row.id,))
            found[row.id] = row
            spec = state.specs.get(row.spec_id) if row.spec_id else None
            report.issues += record_issues(row, spec, today, state.sites[row.source_id])
        report.issues += set_issues(found.values(), state)
        return tuple(found.values())


def twins_of(
    state: LedgerState, known: KnownObservations, row: Observation
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Other rows of the same price that still stand: the same record, and those read otherwise."""
    same, alike = list[str](), list[str]()
    for name in known.with_duplicate_key(row.duplicate_key):
        twin = known.stored(name)
        standing = twin and name != row.id and name not in state.corrections
        if twin and standing and visible(twin, state):  # a hidden one is not even hinted at
            (same if row.says_the_same(twin) else alike).append(name)
    return tuple(same), tuple(alike)


def _comes_back(
    state: LedgerState, known: KnownObservations, row: Observation, gone: Collection[str] = ()
) -> Issue | None:
    """Why a new record may not be added, by an import or as a replacement: it would bring back
    a price that was already ruled out. `gone` is being withdrawn right now."""
    if row.role is Role.CALIBRATION:
        last = known.last_verification_day(row.source_id, row.page_host)
        if row.observed_date <= last:
            # Under a new identifier, of the row or of its shop, an old verification price would
            # become calibration. Refused by its day alone, which says nothing about hidden prices.
            message = f"nơi bán hoặc trang này từng để kiểm chứng; chỉ nhận giá đọc sau ngày {last}"
            return Issue(Level.ERROR, "moved_role", row.id, message)
    if visible(row, state):
        same = [
            name
            for name in known.with_duplicate_key(row.duplicate_key)
            if (twin := known.stored(name)) and row.says_the_same(twin)
        ]
        if same and all(name in gone or state.rejected(name) for name in same):
            message = f"giống hệt {same[0]}, dòng đã bị đính chính, rút hoặc thấy không khớp"
            return Issue(Level.ERROR, "withdrawn", row.id, message)
    return None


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
