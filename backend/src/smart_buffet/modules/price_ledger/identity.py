"""When two records are about one company, or about one product. Pure rules, no storage.

Both answer from what was written down. A company under a name and a code nobody recorded, or a
product the shop renamed, is still taken for another one.
"""

from __future__ import annotations

import re
import unicodedata
from collections import defaultdict
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from urllib.parse import parse_qsl, unquote, urlsplit

from smart_buffet.modules.price_ledger.models import (
    GRAMS,
    UNKNOWN,
    Correction,
    Exclusion,
    Observation,
    OwnerGroup,
    Role,
)

DIGIT_GAP = r"[\s.\-–]+"  # what people put between the digits of one number
_NOT_SAID = frozenset({"", UNKNOWN.casefold(), "không rõ", "unspecified"})
_NO_NAME = _NOT_SAID | {"n a", "na", "không biết", "không có", "chưa rõ", "chưa biết", "chưa có"}
_TRACKING = re.compile(
    r"utm_\w+|fbclid|gclid|gbraid|wbraid|gad_source|msclkid|srsltid|_gl|_pos|_sid|_ss", re.I
)


def flat(text: str) -> str:
    """In its plain form, without the characters nobody sees."""
    plain_form = unicodedata.normalize("NFKC", text)
    return "".join(c for c in plain_form if unicodedata.category(c) != "Cf")


def plain(text: str) -> str:
    return " ".join(flat(text).casefold().split())


# -- One company (D-81) ------------------------------------------------------------------------


def tax_codes(text: str) -> frozenset[str]:
    """Of organisations. A branch has the code of its company with three more digits, so both are
    one owner. A help against mistakes: a code written in some odd way can still be missed."""
    codes = set[str]()
    for run in re.finditer(rf"\d+(?:{DIGIT_GAP}\d+)*", flat(text)):
        parts = re.findall(r"\d+", run[0])
        for first in range(len(parts)):  # 0123 456 787, whatever number comes before or after
            number = ""
            for part in parts[first : first + 13]:
                number += part
                if len(number) in (10, 13):
                    codes.add(number[:10])
    return frozenset(code for code in codes if _check_digit(code) == int(code[-1]))


def _check_digit(code: str) -> int:
    """The last digit follows from the others, which tells most typing errors and telephones
    apart: one telephone in eleven still fits."""
    weights = (31, 29, 23, 19, 17, 13, 7, 5, 3)
    return 10 - sum(w * int(d) for w, d in zip(weights, code, strict=False)) % 11


def _words_of(name: str) -> str:
    return " ".join(re.sub(r"[\W_]+", " ", plain(name)).split())


def marks(name: str, *texts: str) -> frozenset[str]:
    """What a company is known by: its name, whatever the punctuation, and its tax codes."""
    words = _words_of(name)
    codes = frozenset[str]().union(*map(tax_codes, (name, *texts)))
    return frozenset({f"tên {words}"} if words else ()) | {f"mst {code}" for code in codes}


def owner_marks(group: OwnerGroup) -> frozenset[str]:
    return marks(group.name, group.id, group.evidence)


def says_who(group: OwnerGroup) -> tuple[bool, bool]:
    """Whether its record has a name, not just the identifier, and a tax code."""
    name = _words_of(group.name)
    named = name not in _NO_NAME and name != _words_of(group.id)
    return named, bool(tax_codes(group.evidence) | tax_codes(group.name) | tax_codes(group.id))


def written_again(old: OwnerGroup, new: OwnerGroup) -> bool:
    """Whether a shop that went from one record to the other had its company recorded once more,
    with a name and a code: then a wrong name or code of the old record no longer counts. A new
    record that says less corrects nothing."""
    return all(says_who(new)) and bool(owner_marks(old) & owner_marks(new))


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


def _may_be_one(one: _Said, other: _Said) -> bool:
    """On one page and under one name. What only one of them says does not set them apart."""
    return all(a is None or b is None or a == b for a, b in zip(one, other, strict=True))


def _disagree(one: Observation, other: Observation) -> bool:
    """Whether two readings of one product on one day tell another price, or another kind of
    price. One that found none, when the page did not load, says nothing against one that did; and
    a reader who took the same price for that of something else only rules out that reading."""
    if one.price is None or other.price is None:
        return False
    a, b = one.price_per_kg, other.price_per_kg
    differ = round(a) != round(b) if a and b else one.price != other.price
    return differ or (one.promo, one.price_type) != (other.promo, other.price_type)


_Place = tuple[str, str, str]  # source, ingredient, page
_Said = tuple[object, ...]  # the specification and the details
_Key = tuple[_Place, str, _Said]  # with the name in between


def _key(row: Observation) -> _Key:
    place = row.source_id, row.ingredient_id, page_of(row)
    return place, product_name(row), (row.spec_id, *_details(row))


def _words(row: Observation) -> Observation:
    """The same for one record under two identifiers."""
    return replace(row, id="", role=Role.CALIBRATION, comment="")


def _told(row: Observation) -> tuple[object, ...]:
    """The same for two rows that `_disagree` cannot tell apart."""
    amount = row.price_per_kg
    return round(amount) if amount else None, row.price, row.promo, row.price_type


@dataclass
class _Kind:
    """Readings that say the same about the product. Thousands of them are compared as one."""

    last: str = ""
    told: dict[tuple[str, Role], dict[tuple[object, ...], Observation]] = field(
        default_factory=lambda: defaultdict(dict)
    )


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
        # A replacement says what was really read, so it speaks for the row it replaces and for
        # the copies withdrawn with that row. A row only withdrawn was still a newer reading.
        gone = [row for row in rows if row.id in corrections]
        replaced = {_words(row) for row in gone if corrections[row.id].replacement_id}
        skipped = {row.id for row in gone if _words(row) in replaced}
        self._keys: dict[str, _Key] = {}  # by row, for reading an address takes a while
        self._first: dict[_Key, tuple[int, str]] = {}
        self._kinds: dict[_Key, _Kind] = {}
        self._pages = defaultdict[_Place, dict[str, list[_Key]]](lambda: defaultdict(list))
        self._last = dict[_Place, str]()
        self._near = dict[_Key, list[_Key]]()
        self._sorted = dict[tuple[_Place, str], dict[tuple[int, object], list[_Key]]]()
        for row in rows:
            if row.id in skipped:
                continue
            key = self.kind(row)
            place, name, _ = key
            if key not in self._kinds:
                self._kinds[key] = _Kind()
                self._pages[place][name].append(key)
            kind = self._kinds[key]
            kind.last = max(kind.last, row.observed_date)
            self._last[place] = max(self._last.get(place, ""), row.observed_date)
            if row.price is not None and not rejected(row.id):
                kind.told[row.observed_date, row.role][_told(row)] = row

    def kind(self, row: Observation) -> _Key:
        if row.id not in self._keys:
            self._keys[row.id] = _key(row)
        return self._keys[row.id]

    def precedence(self, row: Observation) -> tuple[int, str, str]:
        """Which of several readings speaks first: the one that leaves least unsaid. Their words
        decide between equals; the identifier only between readings that say the same."""
        key = self.kind(row)
        if key not in self._first:
            self._first[key] = sum(said is None for said in key[2]), repr(key)
        return *self._first[key], row.id

    def near(self, row: Observation) -> list[_Key]:
        """The kinds of reading that can be of the same product, its own among them. Without a
        name it could be any product of the page, and is held against all of them."""
        key = self.kind(row)
        if key not in self._near:
            place, name, said = key
            self._near[key] = [
                other
                for near in ({name, ""} if name else self._pages.get(place, {}).keys())
                for other in self._candidates(place, near, said)
                if _may_be_one(said, other[2])
            ]
        return self._near[key]

    def _candidates(self, place: _Place, name: str, said: _Said) -> list[_Key]:
        """All of this name, or fewer when one detail alone rules the others out. A page can hold
        thousands, and then comparing each with each would take minutes."""
        keys = self._pages.get(place, {}).get(name, [])
        if len(keys) < 10:
            return keys
        if (place, name) not in self._sorted:
            found = self._sorted[place, name] = defaultdict(list)
            for key in keys:
                for number, detail in enumerate(key[2]):
                    found[number, detail].append(key)
        by = self._sorted[place, name]
        few = min(
            (
                (by.get((number, detail), []), by.get((number, None), []))
                for number, detail in enumerate(said)
                if detail is not None
            ),
            key=lambda pair: len(pair[0]) + len(pair[1]),
            default=(keys, []),
        )
        return few[0] + few[1]

    def against(self, row: Observation) -> Exclusion | None:
        """Why this reading gives no price, whatever it says itself."""
        if not self.kind(row)[1]:
            return Exclusion.UNNAMED
        kinds = [self._kinds[key] for key in self.near(row)]
        if any(kind.last > row.observed_date for kind in kinds):
            return Exclusion.OUTDATED
        today = row.observed_date, row.role  # a hidden price is not hinted at
        told = (other for kind in kinds for other in kind.told.get(today, {}).values())
        return Exclusion.DISPUTED if any(_disagree(row, other) for other in told) else None

    def page_read_on(self, row: Observation) -> str:
        """The last day anything was read on the page of this row."""
        return self._last.get(self.kind(row)[0], "")
