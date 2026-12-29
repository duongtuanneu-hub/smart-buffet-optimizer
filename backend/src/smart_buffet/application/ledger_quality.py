"""What is wrong or weak about the stored prices. Reports only; nothing is left out because of it.

Prices of a verification set nobody has opened are never shown or hinted at.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from math import log
from statistics import median

from smart_buffet.application.ledger_ports import LedgerState, PriceLedgerRepository
from smart_buffet.domain.price_ledger import (
    FORMS,
    POLICY,
    READABLE,
    UNKNOWN,
    Exclusion,
    IngredientSpec,
    Observation,
    OwnerStatus,
    ReadMethod,
    ReleaseRules,
    RightsBasis,
    RightsStatus,
    Role,
    RoleBasis,
    Verdict,
    broken_rules,
    days_between,
    is_day,
)

OUTLIER_FACTOR = 2.5  # times the middle price of the specification, only ever a warning
OUTLIER_MIN = 4
# What the owner of the product settles, not the record. Told last: they would hide the rest.
TO_SETTLE = frozenset({Exclusion.RIGHTS, Exclusion.OWNER})


class Level(StrEnum):
    ERROR = "error"
    WARNING = "warning"


@dataclass(frozen=True)
class Issue:
    level: Level
    code: str
    where: str
    message: str


def record_issues(
    row: Observation, spec: IngredientSpec | None, today: str, site: str
) -> list[Issue]:
    """What one record says about itself, and about the site of its shop. Never repeats a price."""
    issues = []

    def add(level: Level, code: str, message: str) -> None:
        issues.append(Issue(level, code, row.id, message))

    error, warning = Level.ERROR, Level.WARNING
    page = row.page_host
    if not page:
        add(error, "source_url", "cần địa chỉ http hoặc https, không kèm tài khoản")
    if row.form not in FORMS:
        add(error, "form", "dạng hàng không có trong danh sách")
    if not is_day(row.observed_date):
        add(error, "observed_date", "ngày quan sát không có thật")
    elif row.observed_date > today:
        add(error, "observed_date", "ngày quan sát ở tương lai")
    if row.posted_date and not is_day(row.posted_date):
        add(error, "posted_date", "ngày đăng không có thật")
    elif row.posted_date > row.observed_date:
        add(error, "posted_date", "ngày đăng sau ngày quan sát")
    if (row.status in READABLE) == (row.read_method is ReadMethod.NOT_READ):
        add(error, "read_method", "trạng thái đọc và cách đọc trái nhau")
    if bool(row.size_low) != bool(row.size_unit):
        add(error, "size", "cỡ cần đủ hai cận và đơn vị")
    if row.price is None:
        add(warning, "no_price", "không có giá; để trống, không tính là 0")
    elif row.unit_explicit and row.currency == "VND" and row.price_per_kg is None:
        add(error, "unit", "ghi là có đơn vị nhưng không quy đổi được")
    elif not row.unit_explicit:
        add(warning, "no_unit", "trang không ghi đơn vị")
    if row.price is not None and row.currency != "VND":
        add(warning, "currency", "không phải VND nên chưa quy đổi được")
    if row.spec_id is None:
        add(warning, "spec_unknown", "quy cách UNKNOWN")
    elif spec and spec.size_unit and not row.size_unit:
        add(warning, "size_unknown", "trang không ghi cỡ mà quy cách cần")
    if row.species == UNKNOWN:
        add(warning, "species_unknown", "không rõ loài")
    if row.form == "unspecified":
        add(warning, "form_unknown", "không rõ dạng hàng")
    if row.several_prices_unclear:
        add(warning, "several_prices", "nhiều giá không rõ quy cách")
    if row.area.casefold() in ("", "unknown", "không rõ"):
        add(warning, "area_unknown", "không rõ khu vực")
    if not row.posted_date:
        add(warning, "no_posted_date", "trang không ghi ngày đăng giá")
    if row.read_method in (ReadMethod.AI, ReadMethod.AI_TWICE):
        add(warning, "read_by_ai", "đọc qua công cụ AI, chưa có người đối chiếu")
    if not site:
        add(warning, "site_unknown", "nơi bán chưa khai trang web; giá được lưu nhưng không tính")
    elif page and page != site:
        message = (
            f"đọc ở {page}, không phải trang {site} của nơi bán; giá được lưu nhưng không tính"
        )
        add(warning, "other_host", message)
    return issues


def visible(row: Observation, state: LedgerState) -> bool:
    """Whether its price may be shown: verification prices only once their set was opened."""
    return row.role is Role.CALIBRATION or seen_before(row.source_id, state)


def seen_before(source_id: str, state: LedgerState) -> bool:
    """A shop of the split made before the ledger: its prices are known, so they judge nothing."""
    return any(state.groups[g].role_basis is RoleBasis.LEGACY for g in state.owners[source_id])


def set_issues(rows: Iterable[Observation], state: LedgerState) -> list[Issue]:
    """What only shows when records are put side by side."""
    issues, by_product, by_spec = [], defaultdict(list), defaultdict(list)
    for row in rows:
        amount = row.price_per_kg
        if amount is None or not visible(row, state):
            continue
        name = row.product_name.casefold().strip()
        by_product[row.source_id, row.ingredient_id, row.spec_id, name, row.observed_date].append(
            (row.id, amount)
        )
        spec = state.specs[row.spec_id] if row.spec_id else None
        if row.spec_id and state.own_page(row) and not broken_rules(row, spec, _today(row)):
            by_spec[row.spec_id].append((row.id, amount))
    for found in by_product.values():
        if len({round(amount) for _, amount in found}) > 1:
            names = ", ".join(sorted(i for i, _ in found))
            message = f"cùng nơi bán, sản phẩm và ngày nhưng khác giá mỗi kg: {names}"
            issues.append(Issue(Level.WARNING, "conflict", min(i for i, _ in found), message))
    for spec_id, found in by_spec.items():
        if len(found) < OUTLIER_MIN:
            continue
        middle = median(amount for _, amount in found)
        for name, amount in found:
            if abs(log(amount / middle)) > log(OUTLIER_FACTOR):
                message = f"lệch quá {OUTLIER_FACTOR:g} lần trung vị của {spec_id}; vẫn được tính"
                issues.append(Issue(Level.WARNING, "outlier", name, message))
    return issues


def _today(row: Observation) -> ReleaseRules:
    """Rules under which age plays no part."""
    return ReleaseRules(as_of=row.observed_date)


@dataclass
class QualityReport:
    event: int
    observations: int = 0
    by_role: Counter[str] = field(default_factory=Counter)
    sources: int = 0
    rights: Counter[str] = field(default_factory=Counter)
    owners_verified: int = 0
    owners: int = 0
    issues: Counter[str] = field(default_factory=Counter)
    examples: dict[str, list[Issue]] = field(default_factory=dict)
    corrected: int = 0
    reviewed: int = 0
    passing: int = 0  # calibration rows that may be used today
    # As if every source had been approved and every shop verified as an owner of its own.
    passing_if_settled: int = 0
    reasons: Counter[str] = field(default_factory=Counter)  # first reason of each row
    specs: int = 0
    specs_priced: int = 0  # with as many owners as the rules ask for
    specs_if_settled: int = 0
    owners_if_settled: dict[str, int] = field(default_factory=dict)  # by specification
    due: list[tuple[str, int]] = field(default_factory=list)  # rows to read again, with their age
    dish_links: int = 0
    dish_links_unknown: int = 0
    dishes: int = 0
    dishes_without_ingredient: int = 0
    oldest: str = ""
    newest: str = ""
    leaks: list[str] = field(default_factory=list)
    past_leaks: list[str] = field(default_factory=list)  # settled: the old rows no longer count


def quality_report(
    ledger: PriceLedgerRepository, rules: ReleaseRules, recheck_days: int = POLICY.recheck_days
) -> QualityReport:
    state = ledger.state()
    report = QualityReport(
        state.event,
        sources=len(state.sources),
        specs=len(state.specs),
        dishes=len(state.dishes),
        dish_links=len(state.dish_ingredients),
        dish_links_unknown=sum(link.spec_id is None for link in state.dish_ingredients),
        dishes_without_ingredient=len(
            state.dishes.keys() - {link.dish_id for link in state.dish_ingredients}
        ),
        corrected=len(state.corrections),
        reviewed=len(state.reviews),
        leaks=leaks(state),
        past_leaks=past_leaks(state),
    )
    report.rights.update(state.rights_of(s)[0].value for s in state.sources)
    owners = {state.owner_of(s).id: state.owner_of(s) for s in state.sources}
    report.owners = len(owners)
    report.owners_verified = sum(owner.verified for owner in owners.values())
    priced, possible = defaultdict[str, set[str]](set), defaultdict[str, set[str]](set)
    kept, seen = [], dict[str, str]()
    counted, countable = set[str](), set[str]()  # duplicate keys, as it is and if settled
    newest = dict[tuple[str, str, str], tuple[str, str]]()  # of a page: day and row
    today = rules.as_of

    def note(issue: Issue) -> None:
        report.issues[issue.code] += 1
        report.examples.setdefault(issue.code, [])
        if len(report.examples[issue.code]) < 3:
            report.examples[issue.code].append(issue)

    for row in ledger.observations(state.event):
        report.observations += 1
        report.by_role[row.role.value] += 1
        report.oldest = min(report.oldest or row.observed_date, row.observed_date)
        report.newest = max(report.newest, row.observed_date)
        if row.id in state.corrections:
            report.reasons[Exclusion.SUPERSEDED.value] += 1
            continue
        kept.append(row)
        spec = state.specs.get(row.spec_id) if row.spec_id else None
        for issue in record_issues(row, spec, today, state.sites[row.source_id]):
            note(issue)
        key = row.duplicate_key
        if visible(row, state) and (twin := seen.setdefault(key, row.id)) != row.id:
            note(Issue(Level.WARNING, "duplicate", row.id, f"trùng với {twin}, chỉ tính một lần"))
        reasons = exclusions(row, state, rules)
        own = [reason for reason in reasons if reason not in TO_SETTLE]
        spec_id, owner = row.spec_id or "", state.owner_of(row.source_id).id
        if not own and key in countable:
            own = [Exclusion.DUPLICATE]
        if not reasons and key in counted:
            reasons = [Exclusion.DUPLICATE]
        if reasons:
            report.reasons[(own or reasons)[0].value] += 1
        else:
            counted.add(key)
            report.passing += 1
            priced[spec_id].add(owner)
        if not own:
            countable.add(key)
            report.passing_if_settled += 1
            possible[spec_id].add(owner)
        if own in ([], [Exclusion.EXPIRED]):
            place = (row.source_id, spec_id, f"{row.source_url} {row.product_name}")
            newest[place] = max(newest.get(place, ("", "")), (row.observed_date, row.id))
    for issue in set_issues(kept, state):
        note(issue)
    enough = rules.min_groups or 1
    report.specs_priced = sum(len(found) >= enough for found in priced.values())
    report.specs_if_settled = sum(len(found) >= enough for found in possible.values())
    report.owners_if_settled = {name: len(possible.get(name, ())) for name in state.specs}
    ages = ((name, days_between(day, today)) for day, name in newest.values())
    report.due = sorted(
        ((name, age) for name, age in ages if age >= recheck_days),
        key=lambda pair: (-pair[1], pair[0]),
    )
    return report


def exclusions(row: Observation, state: LedgerState, rules: ReleaseRules) -> list[Exclusion]:
    """Every reason, from the source to the record. Empty: the row gives a price."""
    found = []
    if row.id in state.corrections:
        found.append(Exclusion.SUPERSEDED)
    if not rights_allow(row.source_id, state, rules):
        found.append(Exclusion.RIGHTS)
    if not state.own_page(row):  # whose page it is decides whether the price may be used
        found.append(Exclusion.OTHER_PAGE)
    owner = state.owner_of(row.source_id)
    if not (owner.verified or rules.assumed_owners or rules.older):
        found.append(Exclusion.OWNER)
    if owner.role is not row.role:
        found.append(Exclusion.LEAKED)
    if row.role is not Role.CALIBRATION:
        found.append(Exclusion.ROLE)
    reviews = state.reviews.get(row.id)
    if reviews and reviews[-1].verdict is Verdict.MISMATCH:
        found.append(Exclusion.REVIEW)
    return found + broken_rules(row, state.specs.get(row.spec_id or ""), rules)


def judged(
    rows: Iterable[Observation], state: LedgerState, rules: ReleaseRules
) -> Iterator[tuple[Observation, list[Exclusion]]]:
    """Each row with its reasons. Of identical rows that pass, only the first counts."""
    seen = set[str]()
    for row in rows:
        why = exclusions(row, state, rules)
        if not why:
            if row.duplicate_key in seen:
                why = [Exclusion.DUPLICATE]
            seen.add(row.duplicate_key)
        yield row, why


def rights_allow(source_id: str, state: LedgerState, rules: ReleaseRules) -> bool:
    """Closed unless approved for this scope. A simulation may assume more and says so."""
    status, scope = state.rights_of(source_id)
    if status is RightsStatus.APPROVED:
        based = rules.older or state.decisions[source_id][-1][1].basis is not RightsBasis.NONE
        return based and (scope == rules.scope or scope == "public_aggregate")
    check = state.latest_check(source_id)
    return (
        status is RightsStatus.UNCLEAR
        and check is not None
        and check.finding in rules.assumed_findings
    )


def _links(state: LedgerState, pages: Mapping[str, frozenset[str]]) -> dict[str, list[str]]:
    """What several shops have in common: a page, or an owner that was confirmed at any time.

    Shops that were ever confirmed as one owner still are when only some of them move to another:
    who owns them did not change, only what is known.
    """
    found: dict[str, list[str]] = defaultdict(list)
    for source in state.sources.values():
        for host in {state.sites[source.id], *pages.get(source.id, ())} - {""}:
            found[f"trang {host}"].append(source.id)
        for group in set(state.owners[source.id]):
            if state.groups[group].status is OwnerStatus.CONFIRMED:
                found[f"chủ {group}"].append(source.id)
    return {name: shops for name, shops in sorted(found.items()) if len(shops) > 1}


def linked_shops(state: LedgerState, pages: Mapping[str, frozenset[str]]) -> dict[str, str]:
    """For each shop, the one that stands for all shops linked to it, directly or through others.

    Shops without prices count as well: they can be what shows that two others are one owner.
    """
    parent = {source: source for source in state.sources}

    def top(shop: str) -> str:
        while parent[shop] != shop:
            parent[shop] = parent[parent[shop]]
            shop = parent[shop]
        return shop

    for first, *others in _links(state, pages).values():
        for other in others:
            parent[top(other)] = top(first)
    return {source: top(source) for source in state.sources}


def leaks(state: LedgerState) -> list[str]:
    """Signs that one owner has prices on both sides now. Different names alone prove nothing.

    Joining the shops under one owner settles it. So does withdrawing the prices of one side,
    which is the way out of a wrong address or a wrong owner.
    """
    linked = linked_shops(state, state.pages)
    roles: dict[str, set[Role]] = defaultdict(set)
    shops: dict[str, list[str]] = defaultdict(list)
    names: dict[str, list[str]] = defaultdict(list)
    for shop, top in sorted(linked.items()):
        shops[top].append(shop)
        if state.pages.get(shop):
            roles[top].add(state.owner_of(shop).role)
    for name, joined in _links(state, state.pages).items():
        names[linked[joined[0]]].append(name)
    return [
        f"{', '.join(names[top])}: nối các nơi bán ở cả hai vai trò ({', '.join(shops[top])});"
        " hãy gộp hết vào một mã chủ mới, hoặc rút giá của một bên"
        for top, found in roles.items()
        if len(found) > 1
    ]


def past_leaks(state: LedgerState) -> list[str]:
    return [
        f"{source}: từng ở cả hai vai trò; dòng cũ không được tính"
        for source in state.sources
        if len({state.groups[g].role for g in state.owners[source]}) > 1
    ]
