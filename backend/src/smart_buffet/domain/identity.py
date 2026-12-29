"""When two records are about one company, or about one product. Pure rules, no storage.

Both answer from what was written down. A company under a name and a code nobody recorded, or a
product the shop renamed, is still taken for another one.
"""

from __future__ import annotations

import re
import unicodedata
from collections import defaultdict
from collections.abc import Callable, Collection, Iterable, Mapping, Sequence
from urllib.parse import parse_qsl, unquote, urlsplit

from smart_buffet.domain.price_ledger import (
    GRAMS,
    UNKNOWN,
    Correction,
    Exclusion,
    Observation,
    OwnerGroup,
)

DIGIT_GAP = r"[\s.\-–]+"  # what people put between the digits of one number
_NOT_SAID = frozenset({"", UNKNOWN.casefold(), "không rõ", "unspecified"})
_TRACKING = re.compile(r"utm_\w+|fbclid|gclid|srsltid|_gl")


def plain(text: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


# -- One company (D-81) ------------------------------------------------------------------------


def tax_codes(text: str) -> frozenset[str]:
    """Of organisations. A branch has the code of its company with three more digits, so both are
    one owner. A help against mistakes: a code written in some odd way can still be missed."""
    flat = unicodedata.normalize("NFKC", text)
    together = re.sub(rf"(?<=\d){DIGIT_GAP}(?=\d)", "", flat)  # 0123 456 787
    numbers = re.findall(r"\d+", f"{flat} {together}")
    codes = {number[:10] for number in numbers if len(number) in (10, 13)}
    return frozenset(code for code in codes if _check_digit(code) == int(code[-1]))


def _check_digit(code: str) -> int:
    """The last digit follows from the others, so a typing error or a telephone is told apart."""
    weights = (31, 29, 23, 19, 17, 13, 7, 5, 3)
    return 10 - sum(w * int(d) for w, d in zip(weights, code, strict=False)) % 11


def marks(name: str, *texts: str) -> frozenset[str]:
    """What a company is known by: its name, whatever the punctuation, and its tax codes."""
    words = " ".join(re.sub(r"[\W_]+", " ", plain(name)).split())
    codes = frozenset[str]().union(*map(tax_codes, (name, *texts)))
    return frozenset({f"tên {words}"} if words else ()) | {f"mst {code}" for code in codes}


def owner_marks(group: OwnerGroup) -> frozenset[str]:
    return marks(group.name, group.id, group.evidence)


def clusters(names: Iterable[str], links: Iterable[Sequence[str]]) -> dict[str, str]:
    """For each name, the first in order of all it is linked to, directly or through others."""
    parent = {name: name for name in names}

    def top(name: str) -> str:
        while parent[name] != name:
            parent[name] = parent[parent[name]]
            name = parent[name]
        return name

    for first, *others in links:
        for other in others:
            low, high = sorted((top(first), top(other)))
            parent[high] = low
    return {name: top(name) for name in parent}


# -- One product (D-83) ------------------------------------------------------------------------


def page_of(row: Observation) -> str:
    """The address without what does not choose a product. `#/item/5` does on some sites."""
    try:
        parts = urlsplit(row.source_url)
    except ValueError:
        return row.source_url
    chosen = sorted(
        (key, value)
        for key, value in parse_qsl(parts.query, keep_blank_values=True)
        if not _TRACKING.fullmatch(key)
    )
    place = parts.fragment if set(parts.fragment) & set("/=") else ""
    return f"{row.page_host}{unquote(parts.path).rstrip('/')} {chosen} {place}"


def product_name(row: Observation) -> str:
    name = plain(row.product_name)
    return "" if name in _NOT_SAID else name


def _details(row: Observation) -> tuple[object, ...]:
    """What tells two offers under one name and address apart. None: the reading does not say."""

    def said(text: str) -> str | None:
        found = plain(text)
        return None if found in _NOT_SAID else found

    size = None
    if row.size_low and row.size_high:
        low, high = row.size_low, row.size_high
        if row.size_unit == "g_each":
            low, high = 1000 / high, 1000 / low
        size = round(low, 1), round(high, 1)
    piece = (row.piece_g_low, row.piece_g_high) if row.piece_g_low and row.piece_g_high else None
    grams = GRAMS.get(row.unit) if row.unit_explicit else None
    pack = round(row.quantity * grams, 3) if row.quantity and grams else None
    return size, pack, piece, *map(said, (row.form, row.species, row.grade, row.area))


def _may_be_one(one: Observation, other: Observation) -> bool:
    """On one page and under one name. What only one of them says does not set them apart."""
    pairs = zip((one.spec_id, *_details(one)), (other.spec_id, *_details(other)), strict=True)
    return all(a is None or b is None or a == b for a, b in pairs)


def _disagree(one: Observation, other: Observation) -> bool:
    """Whether two readings of one product on one day tell another price, or another kind of
    price. One that found none, when the page did not load, says nothing against one that did; and
    a reader who took the same price for that of something else only rules out that reading."""
    if one.price is None or other.price is None:
        return False
    a, b = one.price_per_kg, other.price_per_kg
    differ = round(a) != round(b) if a and b else one.price != other.price
    return differ or (one.promo, one.price_type) != (other.promo, other.price_type)


class Readings:
    """Several readings of the same products. Only the newest of a product may give a price, and
    when that one is no good, an older one does not come back."""

    def __init__(
        self,
        rows: Iterable[Observation],
        corrections: Mapping[str, Correction],
        rejected: Callable[[str], bool],
    ) -> None:
        rows = list(rows)
        self._rejected = rejected
        # A replacement says what was really read, so it speaks for the row it replaces and for
        # the copies withdrawn with that row. A row only withdrawn was still a newer reading.
        replaced = {
            row.duplicate_key
            for row in rows
            if (made := corrections.get(row.id)) and made.replacement_id
        }
        self._pages = defaultdict[tuple[str, str, str], dict[str, list[Observation]]](
            lambda: defaultdict(list)
        )
        for row in rows:
            if row.id not in corrections or row.duplicate_key not in replaced:
                self._pages[self._place(row)][product_name(row)].append(row)

    @staticmethod
    def _place(row: Observation) -> tuple[str, str, str]:
        return row.source_id, row.ingredient_id, page_of(row)

    def _others(self, row: Observation) -> list[Observation]:
        """Without a name it could be any product of the page, and is held against all of them."""
        page, name = self._pages.get(self._place(row), {}), product_name(row)
        names = {name, ""} if name else page.keys()
        return [
            other
            for near in names
            for other in page.get(near, ())
            if other.id != row.id and _may_be_one(row, other)
        ]

    def against(self, row: Observation) -> Exclusion | None:
        """Why this reading gives no price, whatever it says itself."""
        if not product_name(row):
            return Exclusion.UNNAMED
        others = self._others(row)
        if any(other.observed_date > row.observed_date for other in others):
            return Exclusion.OUTDATED
        if any(
            other.observed_date == row.observed_date
            and other.role is row.role  # a hidden price is not hinted at
            and not self._rejected(other.id)
            and _disagree(row, other)
            for other in others
        ):
            return Exclusion.DISPUTED
        return None

    def repeats(self, row: Observation, counted: Collection[str]) -> bool:
        """Whether another reading of this product on this day counts already."""
        return any(
            other.id in counted and other.observed_date == row.observed_date
            for other in self._others(row)
        )
