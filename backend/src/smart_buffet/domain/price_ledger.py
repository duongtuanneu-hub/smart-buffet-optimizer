"""Prices as observed: what was seen, where, by whom, and what it may be used for.

Pure rules, no storage. Nothing here names a particular ingredient: what a price is the price of
is data (`IngredientSpec`). The app that judges tickets does not read any of this.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import asdict, dataclass, replace
from datetime import date
from enum import StrEnum
from statistics import median
from typing import Any
from urllib.parse import urlsplit

# 2: a price counts only when read on the site of its shop.
# 3: no promotions, only verified owners, only rights with a basis, one company is one owner, and
#    only the newest reading of a product (D-80 to D-83).
RULE_VERSION = "price-rules-3"
OLDER_RULES = "price-rules-2"  # still worked out, so that what it gave can be checked
UNKNOWN = "UNKNOWN"
GRAMS = {"kg": 1000.0, "g": 1.0}
SMALLEST, LARGEST = 0.001, 1e12  # beyond these a number is a typing error, and sums may overflow
SIZE_UNITS = frozenset({"con_per_kg", "g_each"})
FORMS = frozenset({"live", "chilled", "frozen", "cut", "fillet", "cooked", "unspecified"})


class Role(StrEnum):
    CALIBRATION = "calibration"
    VERIFICATION = "verification"


class RoleBasis(StrEnum):
    LEGACY = "legacy_import"  # the split was made before this ledger; its prices were already seen
    HASH = "hash_before_prices"
    JOINED = "joined_owner"


class OwnerStatus(StrEnum):
    ASSUMED = "assumed"  # one shop, taken as its own owner until somebody checks
    CONFIRMED = "confirmed"


class OwnerBasis(StrEnum):
    """What an owner was verified by (D-81)."""

    NONE = ""  # assumed, or confirmed before a basis was asked for: not verified
    LEGAL_ENTITY = "legal_entity"
    TAX_CODE = "tax_code"
    OWNERSHIP_PROOF = "ownership_proof"


class RightsBasis(StrEnum):
    """What the right to use a source rests on (D-82). Silence is no basis."""

    NONE = ""
    TERMS = "terms"  # the terms were read and permit it
    CONSENT = "consent"  # the shop agreed in writing


class TermsFinding(StrEnum):
    PERMITS = "permits"
    SILENT = "silent"  # terms were read and say nothing about copying
    NOT_FOUND = "not_found"
    UNREADABLE = "unreadable"
    FORBIDS = "forbids"


class RightsStatus(StrEnum):
    APPROVED = "approved"
    RESTRICTED = "restricted"
    UNCLEAR = "unclear"
    UNCHECKED = "unchecked"


class RightsScope(StrEnum):
    NONE = "none"
    LOCAL = "local_use"
    PUBLIC = "public_aggregate"


class ReadStatus(StrEnum):
    READ = "read"
    MATCH = "match"
    PRICE_CHANGED = "price_changed"
    DIFFERENT_PRODUCT = "different_product"
    CONTRADICTORY = "contradictory"
    PAGE_GONE = "page_gone"
    BLOCKED = "blocked"
    NOT_READ_RIGHTS = "not_read_rights"


READABLE = frozenset(ReadStatus) - {
    ReadStatus.PAGE_GONE,
    ReadStatus.BLOCKED,
    ReadStatus.NOT_READ_RIGHTS,
}


class ReadMethod(StrEnum):
    DIRECT = "direct"
    AI = "ai_reader"
    AI_TWICE = "ai_reader_twice"
    NOT_READ = "not_read"


class Verdict(StrEnum):
    MATCH = "match"
    MISMATCH = "mismatch"
    GONE = "gone"


class ReleaseKind(StrEnum):
    DRAFT = "draft"
    SIMULATION = "simulation"  # built as if some rights were settled; can never be published


class ReleaseAction(StrEnum):
    APPROVE = "approve"
    PUBLISH = "publish"
    REVOKE = "revoke"


class Exclusion(StrEnum):
    """Why an observation gives no price. None of them looks at how high the price is."""

    SUPERSEDED = "đã được đính chính hoặc rút lại"
    RIGHTS = "quyền sử dụng chưa được duyệt"
    OTHER_PAGE = "trang đọc giá không phải trang đã khai của nơi bán"
    OWNER = "chủ sở hữu chưa được xác minh"
    ROLE = "không thuộc tập hiệu chỉnh"
    LEAKED = "vai trò lúc ghi khác vai trò của chủ sở hữu hiện nay"
    REVIEW = "người kiểm tra thấy không khớp trang nguồn"
    UNREAD = "không đọc được giá trên trang"
    NOT_RETAIL = "không phải giá bán lẻ"
    PROMO = "giá khuyến mãi"
    UNIT = "đơn vị không ghi rõ"
    CURRENCY = "tiền tệ chưa quy đổi được"
    PIECE = "khối lượng một con không rõ"
    SEVERAL = "nhiều giá không rõ quy cách"
    SPEC_UNKNOWN = "quy cách UNKNOWN"
    OTHER_KIND = "khác loại"
    SPECIES_UNKNOWN = "không rõ loài"
    OTHER_SPECIES = "khác loài"
    GRADE = "không rõ hoặc khác cấp cỡ"
    FORM_UNKNOWN = "không ghi dạng hàng"
    OTHER_FORM = "khác dạng hàng"
    SIZE_UNKNOWN = "không ghi cỡ"
    OTHER_SIZE = "khác cỡ"
    FUTURE = "quan sát sau ngày tính"
    EXPIRED = "quá thời hạn đã cấu hình"
    UNNAMED = "không ghi tên sản phẩm nên không biết là sản phẩm nào"
    OUTDATED = "đã có lần đọc mới hơn của cùng sản phẩm"
    DISPUTED = "các lần đọc cùng ngày của sản phẩm này trái nhau"
    DUPLICATE = "trùng một quan sát khác"


@dataclass(frozen=True)
class Ingredient:
    id: str
    name: str


@dataclass(frozen=True)
class IngredientSpec:
    """What a price is the price of. Without sizes, any size counts."""

    id: str
    ingredient_id: str
    label: str
    forms: tuple[str, ...]
    size_low: float | None = None
    size_high: float | None = None
    size_unit: str = ""
    species: str = ""
    grade: str = ""

    def __post_init__(self) -> None:
        _as_floats(self, "size_low", "size_high")


@dataclass(frozen=True)
class MenuDish:
    """A dish of one restaurant. It is not an ingredient, and a restaurant is not a seller."""

    id: str
    restaurant_id: str
    name: str


@dataclass(frozen=True)
class DishIngredient:
    dish_id: str
    ingredient_id: str
    state: str  # raw or precooked
    spec_id: str | None  # None: the menu does not say, and nobody may guess


@dataclass(frozen=True)
class OwnerGroup:
    """Whoever stands behind one or more shops. Its role never changes."""

    id: str
    name: str
    status: OwnerStatus
    role: Role
    role_basis: RoleBasis
    evidence: str
    basis: OwnerBasis = OwnerBasis.NONE

    @property
    def verified(self) -> bool:
        return self.status is OwnerStatus.CONFIRMED and self.basis is not OwnerBasis.NONE


@dataclass(frozen=True)
class Source:
    """A shop on one site. A shop with two sites is two sources, joined under one owner."""

    id: str
    name: str
    host: str  # as declared

    @property
    def site(self) -> str:
        """Comparable with `Observation.page_host`. Empty: nobody can tell which pages are its."""
        text = self.host.strip()
        return web_host(text if "://" in text else f"https://{text}")


@dataclass(frozen=True)
class RightsCheck:
    """What a page says about using its data. A fact, not a permission."""

    source_id: str
    finding: TermsFinding
    robots_status: str
    robots_detail: str
    terms_url: str
    terms_summary: str
    checked_date: str


@dataclass(frozen=True)
class RightsDecision:
    source_id: str
    status: RightsStatus  # approved or restricted
    scope: RightsScope  # use on this machine is one right, showing prices to the public another
    evidence: str
    basis: RightsBasis = RightsBasis.NONE


@dataclass(frozen=True)
class Observation:
    """One price on one page on one day, as printed there. Never changed afterwards."""

    id: str
    source_id: str
    ingredient_id: str
    spec_id: str | None  # the specification it was collected for
    role: Role
    status: ReadStatus
    product_name: str
    form: str
    size_low: float | None
    size_high: float | None
    size_unit: str
    matches_spec: bool
    species: str
    grade: str
    area: str
    price_quote: str
    price: float | None
    currency: str
    quantity: float | None
    unit: str
    unit_explicit: bool
    piece_g_low: float | None
    piece_g_high: float | None
    several_prices_unclear: bool
    promo: bool
    in_stock: str
    price_type: str
    source_url: str
    posted_date: str
    observed_date: str
    read_method: ReadMethod
    comment: str = ""

    def __post_init__(self) -> None:
        _as_floats(self, "size_low", "size_high", "price", "quantity", "piece_g_low")
        _as_floats(self, "piece_g_high")

    @property
    def price_per_kg(self) -> float | None:
        grams = GRAMS.get(self.unit)
        if self.currency != "VND" or not self.price or not self.quantity or not grams:
            return None
        return self.price / self.quantity * (1000 / grams)

    @property
    def conversion(self) -> str:
        """How the price per kilogram was worked out, or why it could not be."""
        amount = self.price_per_kg
        if amount is None:
            return "không quy đổi được: thiếu giá, khối lượng, đơn vị, hoặc không phải VND"
        factor = 1000 / GRAMS[self.unit]
        paid = f"{self.price:.12g} {self.currency} / {self.quantity:.12g} {self.unit}"
        text = f"{paid} × {factor:g} = {amount:.0f} VND/kg"
        if self.piece_g_low and self.piece_g_high:
            # Sold by the piece: whoever read the page worked out the weight, it is not printed.
            text += (
                f" (bán theo con, mỗi con {self.piece_g_low:.12g}-{self.piece_g_high:.12g} g;"
                " khối lượng tính khi đọc, trang không ghi)"
            )
        return text

    def says_the_same(self, other: Observation) -> bool:
        """One record under two identifiers. Stricter than a shared `duplicate_key`, which two
        readings of one price can have although one of them got the species wrong."""
        return self == replace(other, id=self.id, role=self.role, comment=self.comment)

    @property
    def page_host(self) -> str:
        return web_host(self.source_url)

    @property
    def duplicate_key(self) -> str:
        """The same for two records of one price on one page on one day."""
        return fingerprint(
            [
                self.source_id,
                self.ingredient_id,
                self.spec_id,
                self.product_name.casefold().strip(),
                self.form,
                self.size_low,
                self.size_high,
                self.price,
                self.currency,
                self.quantity,
                self.unit,
                self.area,
                self.source_url,
                self.observed_date,
            ]
        )


@dataclass(frozen=True)
class Correction:
    observation_id: str
    replacement_id: str | None  # None: withdrawn, nothing takes its place
    reason: str


@dataclass(frozen=True)
class Review:
    """Somebody opened the page and compared it with the record."""

    observation_id: str
    verdict: Verdict
    reviewer: str
    note: str


@dataclass(frozen=True)
class ReleaseRules:
    """Everything besides the data that decides a release. `None` means nobody has decided."""

    as_of: str
    min_groups: int | None = None  # confirmed, independent owners behind each price
    max_age_days: int | None = None
    rounding: int = 1000
    widest_piece: float = 1.5
    assumed_findings: tuple[str, ...] = ()  # simulation only: findings treated as approved
    scope: str = RightsScope.LOCAL
    with_promo: bool = False  # simulation only: promotions count
    assumed_owners: bool = False  # simulation only: a shop nobody verified is its own owner
    version: str = RULE_VERSION

    @property
    def older(self) -> bool:
        """Before the policy, promotions, unverified owners, rights without a basis and every
        reading of a product counted."""
        return self.version == OLDER_RULES

    @property
    def kind(self) -> ReleaseKind:
        assumed = self.assumed_findings or self.with_promo or self.assumed_owners
        return ReleaseKind.SIMULATION if assumed else ReleaseKind.DRAFT

    def stated(self) -> dict[str, Any]:
        """As stored and hashed. The version stands beside it, and older rules say what they
        said then."""
        values = asdict(self)
        del values["version"]
        if self.older:
            del values["with_promo"], values["assumed_owners"]
        return values


@dataclass(frozen=True)
class ReleasePolicy:
    """What the owner asks of a published price (D-80, D-81): the one place for these numbers.

    On trial until real prices show better ones. A release may be stricter, never weaker.
    """

    recheck_days: int = 7  # from this age a price is due to be read again
    max_age_days: int = 14  # beyond this age it may not be used
    min_groups: int = 3  # verified, independent owners behind each price

    def broken_by(self, rules: ReleaseRules) -> list[str]:
        """Why nothing built by these rules may be published, or stay in force."""
        found = []
        if rules.version != RULE_VERSION:
            found.append("được tính bằng phiên bản quy tắc khác, hãy lập bản mới")
        if rules.kind is ReleaseKind.SIMULATION:
            found.append("đây là bản mô phỏng, dựa trên giả định")
        if rules.min_groups is None or rules.min_groups < self.min_groups:
            found.append(f"chính sách cần ít nhất {self.min_groups} chủ sở hữu đã xác minh mỗi giá")
        if rules.max_age_days is None or rules.max_age_days > self.max_age_days:
            found.append(f"chính sách không cho dùng giá quá {self.max_age_days} ngày")
        usual = ReleaseRules(rules.as_of)
        # Asked this way round, a width that is not a number does not pass.
        if rules.rounding != usual.rounding or not rules.widest_piece <= usual.widest_piece:
            found.append("mức làm tròn hoặc độ rộng khối lượng con khác quy tắc chung")
        return found


POLICY = ReleasePolicy()


@dataclass(frozen=True)
class ReleasePrice:
    spec_id: str
    price_per_kg: int | None  # None: no price. Never zero and never taken from elsewhere
    low: int | None
    high: int | None
    groups: int
    confirmed_groups: int
    observations: int
    note: str


@dataclass(frozen=True)
class ReleaseEvidence:
    spec_id: str
    observation_id: str
    owner_group_id: str
    price_per_kg: float


@dataclass(frozen=True)
class Release:
    id: str
    kind: ReleaseKind
    rule_version: str
    rules: ReleaseRules
    ledger_event: int  # the last event the release knows about
    dataset_hash: str
    content_hash: str
    prices: tuple[ReleasePrice, ...] = ()
    evidence: tuple[ReleaseEvidence, ...] = ()


@dataclass(frozen=True)
class ReleaseDecision:
    release_id: str
    action: ReleaseAction
    content_hash: str
    note: str


@dataclass(frozen=True)
class VerificationLock:
    """What was fixed before anyone looked: the release, its rules and how it will be judged."""

    id: str
    release_id: str
    content_hash: str
    dataset_hash: str
    metrics: str  # JSON: names and limits, as written down beforehand
    locked_on: str  # prices seen on an earlier day are not new, whenever they are recorded


@dataclass(frozen=True)
class VerificationOpening:
    lock_id: str
    observations: int
    reason: str


_HOST = re.compile(r"[a-z0-9_-]+(\.[a-z0-9_-]+)+")
_READ_DIFFERENTLY = frozenset("ßς\u200c\u200d")  # one site or another, depending on the browser


def web_host(url: str) -> str:
    """The one way to write a host, for shops and records alike. Subdomains stay apart: they can
    belong to somebody else. Empty when the address is not a plain web address."""
    try:
        parts = urlsplit(url)
    except ValueError:
        return ""
    if parts.scheme not in ("http", "https") or parts.username or parts.password:
        return ""
    host = parts.hostname or ""
    if set(host) & _READ_DIFFERENTLY:
        return ""
    try:
        encoded = host.encode("idna")  # tôm.vn and xn--tm-8ja.vn are one site
        encoded.decode("idna")  # refuses a second way to encode the same name
    except UnicodeError:
        return ""
    # Only now is every letter and dot in its plain form.
    host = encoded.decode().lower().rstrip(".")
    if host.count(".") > 1:
        host = host.removeprefix("www.")
    return host if _HOST.fullmatch(host) else ""


def is_day(text: str) -> bool:
    try:
        return date.fromisoformat(text).isoformat() == text
    except ValueError:
        return False


def fingerprint(value: Any) -> str:
    """The same content gives the same text on every machine."""
    text = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()


def content_hash(record: Any) -> str:
    """Of a flat record: nothing in it may be another record. A basis came later than the first
    records, so an empty one is left out and theirs stay what they were."""
    return fingerprint({k: v for k, v in vars(record).items() if k != "basis" or v})


def _as_floats(record: Any, *names: str) -> None:
    """540000 and 540000.0 are one price and must have one hash."""
    for name in names:
        value = getattr(record, name)
        if isinstance(value, int):
            object.__setattr__(record, name, float(value))


def rights_status(
    check: tuple[int, RightsCheck] | None, decision: tuple[int, RightsDecision] | None
) -> tuple[RightsStatus, RightsScope]:
    """From the latest check and the latest decision, each with the event it came in.

    Only the owner's decision approves. A later check cancels it: the terms may have changed.
    """
    if decision and (check is None or decision[0] > check[0]):
        return decision[1].status, decision[1].scope
    if check is None:
        return RightsStatus.UNCHECKED, RightsScope.NONE
    if refuses(check[1]):
        return RightsStatus.RESTRICTED, RightsScope.NONE
    return RightsStatus.UNCLEAR, RightsScope.NONE


def refuses(check: RightsCheck) -> bool:
    """The page itself says no."""
    return check.finding is TermsFinding.FORBIDS or check.robots_status == "disallows"


def role_by_hash(owner_group_id: str, verification_share: float) -> Role:
    """The role depends on the name alone, so it cannot depend on a price."""
    if not 0 < verification_share < 1:
        raise ValueError("verification_share must be between 0 and 1")
    digest = hashlib.sha256(f"role:{owner_group_id.casefold()}".encode()).digest()
    share = int.from_bytes(digest[:8]) / 2**64
    return Role.VERIFICATION if share < verification_share else Role.CALIBRATION


def size_in(observation: Observation, unit: str) -> float | None:
    """The middle of the printed range, in the unit of the specification."""
    low, high = observation.size_low, observation.size_high
    if not low or not high:
        return None
    middle = (low + high) / 2
    return middle if observation.size_unit == unit else 1000 / middle


def broken_rules(
    observation: Observation, spec: IngredientSpec | None, rules: ReleaseRules
) -> list[Exclusion]:
    """Everything the record itself says against using it, whoever the seller is."""
    seen = observation
    found: list[Exclusion] = []
    if seen.status not in READABLE or not seen.price_quote or not seen.price:
        found.append(Exclusion.UNREAD)
    if seen.price_type != "retail":
        found.append(Exclusion.NOT_RETAIL)
    if seen.promo and not (rules.with_promo or rules.older):
        found.append(Exclusion.PROMO)
    if not seen.unit_explicit or seen.unit not in GRAMS or not seen.quantity:
        found.append(Exclusion.UNIT)
    if seen.currency != "VND":
        found.append(Exclusion.CURRENCY)
    if seen.piece_g_low is not None or seen.piece_g_high is not None:
        low, high = seen.piece_g_low, seen.piece_g_high
        if not low or not high or high > low * rules.widest_piece:
            found.append(Exclusion.PIECE)
    if seen.several_prices_unclear:
        found.append(Exclusion.SEVERAL)
    found += _wrong_kind(seen, spec)
    if seen.observed_date > rules.as_of:
        found.append(Exclusion.FUTURE)
    elif rules.max_age_days is not None and age_days(seen, rules.as_of) > rules.max_age_days:
        found.append(Exclusion.EXPIRED)
    return found


def _wrong_kind(seen: Observation, spec: IngredientSpec | None) -> list[Exclusion]:
    if spec is None:
        return [Exclusion.SPEC_UNKNOWN]
    found = []
    if not seen.matches_spec:
        found.append(Exclusion.OTHER_KIND)
    if spec.species and seen.species != spec.species:
        unknown = seen.species in ("", UNKNOWN)
        found.append(Exclusion.SPECIES_UNKNOWN if unknown else Exclusion.OTHER_SPECIES)
    if spec.grade and seen.grade != spec.grade:
        found.append(Exclusion.GRADE)
    if seen.form not in spec.forms:
        unknown = seen.form == "unspecified"
        found.append(Exclusion.FORM_UNKNOWN if unknown else Exclusion.OTHER_FORM)
    if spec.size_low is not None and spec.size_high is not None:
        size = size_in(seen, spec.size_unit)
        if size is None:
            found.append(Exclusion.SIZE_UNKNOWN)
        elif not spec.size_low <= size <= spec.size_high:
            found.append(Exclusion.OTHER_SIZE)
    return found


def age_days(observation: Observation, as_of: str) -> int:
    """Counted from the day it was seen: the page rarely says when the price was set."""
    return days_between(observation.observed_date, as_of)


def days_between(first: str, last: str) -> int:
    return (date.fromisoformat(last) - date.fromisoformat(first)).days


def price_of(
    spec_id: str,
    counted: Sequence[tuple[Observation, OwnerGroup]],
    rules: ReleaseRules,
) -> tuple[ReleasePrice, tuple[ReleaseEvidence, ...]]:
    """One number per owner, then the middle of the owners: many rows give no owner more weight."""
    by_owner: dict[str, list[float]] = {}
    evidence = []
    for observation, group in sorted(counted, key=lambda pair: pair[0].id):
        amount = observation.price_per_kg
        if amount is None:  # `broken_rules` leaves these out
            raise ValueError("an observation without a price per kilogram cannot be counted")
        by_owner.setdefault(group.id, []).append(amount)
        evidence.append(ReleaseEvidence(spec_id, observation.id, group.id, round(amount, 2)))
    confirmed = len(
        {
            group.id
            for _, group in counted
            if group.verified or (rules.older and group.status is OwnerStatus.CONFIRMED)
        }
    )
    middles = sorted(median(amounts) for amounts in by_owner.values())
    result = ReleasePrice(
        spec_id, None, None, None, len(middles), confirmed, len(counted), "không có quan sát đạt"
    )
    if middles:
        rounded = round(median(middles) / rules.rounding) * rules.rounding
        result = replace(
            result,
            price_per_kg=rounded or None,
            low=round(middles[0]),
            high=round(middles[-1]),
            note="" if rounded else "giá nhỏ hơn mức làm tròn",
        )
    enough = len(middles) if rules.assumed_owners else confirmed
    if middles and rules.min_groups is not None and enough < rules.min_groups:
        note = f"mới có {enough}/{rules.min_groups} chủ sở hữu đã xác nhận"
        result = replace(result, price_per_kg=None, low=None, high=None, note=note)
    return result, tuple(evidence)


def release_of(
    rules: ReleaseRules,
    ledger_event: int,
    dataset_hash: str,
    prices: Iterable[ReleasePrice],
    evidence: Iterable[ReleaseEvidence],
) -> Release:
    """The identifier comes from the content, so the same inputs give the same release."""
    rows, proof = tuple(prices), tuple(evidence)
    digest = fingerprint(
        {
            "rule_version": rules.version,
            "rules": rules.stated(),
            "dataset_hash": dataset_hash,
            "prices": [asdict(row) for row in rows],
            "evidence": [asdict(row) for row in proof],
        }
    )
    name = f"{rules.kind.value}-{rules.as_of}-{digest[:10]}"
    return Release(
        name, rules.kind, rules.version, rules, ledger_event, dataset_hash, digest, rows, proof
    )


def dataset_fingerprint(hashes: Mapping[str, Iterable[str]]) -> str:
    """Of the content hashes of every record that can change a price."""
    digest = hashlib.sha256()
    for kind in sorted(hashes):
        for value in hashes[kind]:
            digest.update(f"{kind}:{value}\n".encode())
    return digest.hexdigest()
