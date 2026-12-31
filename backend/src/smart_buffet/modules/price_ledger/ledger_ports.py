"""What the price use cases need from storage. SQLite implements it; so could PostgreSQL."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass, field
from functools import cached_property
from itertools import pairwise
from typing import Protocol

from smart_buffet.modules.price_ledger.identity import (
    clusters,
    owner_marks,
    says_who,
    written_again,
)
from smart_buffet.modules.price_ledger.models import (
    Correction,
    DishIngredient,
    Ingredient,
    IngredientSpec,
    MenuDish,
    Observation,
    OwnerGroup,
    Release,
    ReleaseDecision,
    Review,
    RightsCheck,
    RightsDecision,
    RightsScope,
    RightsStatus,
    Source,
    Verdict,
    VerificationLock,
    VerificationOpening,
    refuses,
    rights_status,
)


@dataclass(frozen=True)
class Changes:
    """Rows to add together, as one event. Empty means there is nothing new."""

    ingredients: tuple[Ingredient, ...] = ()
    specs: tuple[IngredientSpec, ...] = ()
    restaurants: tuple[tuple[str, str], ...] = ()  # id, name
    dishes: tuple[MenuDish, ...] = ()
    dish_ingredients: tuple[DishIngredient, ...] = ()
    groups: tuple[OwnerGroup, ...] = ()
    sources: tuple[Source, ...] = ()
    owners: tuple[tuple[str, str], ...] = ()  # source, owner group
    checks: tuple[RightsCheck, ...] = ()
    decisions: tuple[RightsDecision, ...] = ()
    observations: tuple[Observation, ...] = ()
    corrections: tuple[Correction, ...] = ()
    reviews: tuple[Review, ...] = ()
    releases: tuple[Release, ...] = ()
    release_decisions: tuple[ReleaseDecision, ...] = ()
    locks: tuple[VerificationLock, ...] = ()
    openings: tuple[VerificationOpening, ...] = ()

    @property
    def empty(self) -> bool:
        return not any(vars(self).values())


@dataclass(frozen=True)
class LedgerState:
    """Everything but the observations, as it was after `event`. Pairs carry their event."""

    event: int
    ingredients: Mapping[str, Ingredient] = field(default_factory=dict)
    specs: Mapping[str, IngredientSpec] = field(default_factory=dict)
    restaurants: Mapping[str, str] = field(default_factory=dict)
    dishes: Mapping[str, MenuDish] = field(default_factory=dict)
    dish_ingredients: tuple[DishIngredient, ...] = ()
    groups: Mapping[str, OwnerGroup] = field(default_factory=dict)
    sources: Mapping[str, Source] = field(default_factory=dict)
    owners: Mapping[str, tuple[str, ...]] = field(default_factory=dict)  # oldest first
    checks: Mapping[str, tuple[tuple[int, RightsCheck], ...]] = field(default_factory=dict)
    decisions: Mapping[str, tuple[tuple[int, RightsDecision], ...]] = field(default_factory=dict)
    corrections: Mapping[str, Correction] = field(default_factory=dict)
    reviews: Mapping[str, tuple[Review, ...]] = field(default_factory=dict)
    releases: Mapping[str, Release] = field(default_factory=dict)  # without prices and evidence
    release_decisions: tuple[tuple[int, ReleaseDecision], ...] = ()
    locks: Mapping[str, tuple[int, VerificationLock]] = field(default_factory=dict)
    openings: tuple[tuple[int, VerificationOpening], ...] = ()
    # The hosts each source's prices come from: those that stand, and also those since corrected.
    pages: Mapping[str, frozenset[str]] = field(default_factory=dict)
    every_page: Mapping[str, frozenset[str]] = field(default_factory=dict)

    def owner_of(self, source_id: str) -> OwnerGroup:
        return self.groups[self.owners[source_id][-1]]

    def company_of(self, source_id: str) -> OwnerGroup:
        """The owner this shop is counted under. Verified owners with one name, tax code or site
        are one company, whatever identifiers they were given (D-81)."""
        return self.groups[self._companies[self.owners[source_id][-1]]]

    @cached_property
    def _companies(self) -> dict[str, str]:
        """For each owner in use. Worked out from what is on record, so it also holds for what was
        written before the program refused such twins, for a restored copy, and for rows written
        past the program.

        An owner that says neither its name nor its tax code is no other company than the one its
        shops came from: otherwise one company could be split into as many as a price needs."""
        unnamed = [self._unnamed(owners) for owners in self.owners.values()]
        return self._used(clusters(self.groups, [*self._known.values(), *filter(None, unnamed)]))

    def _unnamed(self, owners: tuple[str, ...]) -> list[str]:
        """The owner a shop has now and those before it, back to the last one that says who it is.
        What came before that no longer matters: naming its owner sets a shop free."""
        found: list[str] = []
        for owner in (self.groups[name] for name in reversed(owners)):
            if owner.verified:
                found.append(owner.id)
                if any(says_who(owner)):
                    break
        for name in found:  # grows: a record written again leads to what took its place
            found += [new for new in self._rewritten.get(name, ()) if new not in found]
        return found

    @cached_property
    def _known(self) -> dict[str, list[str]]:
        """The verified owners by name, tax code and site."""
        known: dict[str, list[str]] = defaultdict(list)
        for owner in self.groups.values():
            if owner.verified and owner.id not in self.outdated_owners:
                for mark in owner_marks(owner):
                    known[mark].append(owner.id)
        for source in self.sources:
            if (owner := self.owner_of(source)).verified and self.sites[source]:
                known[f"trang {self.sites[source]}"].append(owner.id)
        return known

    def _used(self, company: Mapping[str, str]) -> dict[str, str]:
        """Each owner in use, with the first in use of its company, whatever record links them."""
        used = sorted({self.owners[source][-1] for source in self.sources})
        first: dict[str, str] = {}
        for name in used:
            first.setdefault(company[name], name)
        return {name: first[company[name]] for name in used}

    @cached_property
    def outdated_owners(self) -> frozenset[str]:
        """Records no shop is left with, of a company that was written down again since. Any other
        record keeps saying which name and tax code belong together, in use or not."""
        return frozenset(self._rewritten)

    @cached_property
    def _rewritten(self) -> dict[str, list[str]]:
        """For each outdated owner, the records that took its place."""
        used = {owners[-1] for owners in self.owners.values()}
        found: dict[str, list[str]] = defaultdict(list)
        for owners in self.owners.values():
            for old, new in dict(pairwise(owners)).items():  # where it went the last time
                if old not in used and written_again(self.groups[old], self.groups[new]):
                    found[old].append(new)
        return dict(found)

    @property
    def once_one(self) -> list[list[str]]:
        """Companies counted apart that would be one if outdated records still counted. Whether
        such a record was wrong, or the one in its place left something out, only the owner can
        say."""
        links: dict[str, list[str]] = defaultdict(list)
        for owner in self.groups.values():
            if owner.verified:
                for mark in owner_marks(owner):
                    links[mark].append(owner.id)
        rewritten = ([old, *new] for old, new in self._rewritten.items())
        unnamed = filter(None, map(self._unnamed, self.owners.values()))
        ever = clusters(self.groups, [*links.values(), *rewritten, *unnamed])
        found: dict[str, set[str]] = defaultdict(set)
        for name, company in self._companies.items():
            found[ever[name]].add(company)
        return sorted(sorted(names) for names in found.values() if len(names) > 1)

    def twins_of(self, owner: str) -> list[str]:
        """Other identifiers in use with a name, tax code or site of this one."""
        company = self._used(clusters(self.groups, self._known.values()))
        return [
            name for name, found in company.items() if found == company[owner] and name != owner
        ]

    @property
    def same_owner(self) -> list[list[str]]:
        """Identifiers in use that stand for one company."""
        found: dict[str, list[str]] = defaultdict(list)
        for owner, company in sorted(self._companies.items()):
            found[company].append(owner)
        return [owners for owners in found.values() if len(owners) > 1]

    def latest_check(self, source_id: str) -> RightsCheck | None:
        return self.checks[source_id][-1][1] if self.checks.get(source_id) else None

    def rejected(self, observation_id: str) -> bool:
        """Corrected, withdrawn, or compared with its page and found wrong."""
        reviews = self.reviews.get(observation_id, ())
        wrong = any(review.verdict is Verdict.MISMATCH for review in reviews[-1:])
        return wrong or observation_id in self.corrections

    @cached_property
    def sites(self) -> dict[str, str]:
        """The site of each source, empty when it has none."""
        return {source.id: source.site for source in self.sources.values()}

    @cached_property
    def _neighbours(self) -> dict[str, tuple[str, ...]]:
        """For each source, the others on the same site."""
        shops: dict[str, list[str]] = defaultdict(list)
        for source, site in self.sites.items():
            shops[site].append(source)
        return {
            source: tuple(other for other in shops[site] if site and other != source)
            for source, site in self.sites.items()
        }

    def own_page(self, row: Observation) -> bool:
        """Whether a price was read on the site its shop declared. The rights cover no other."""
        site = self.sites[row.source_id]
        return bool(site) and row.page_host == site

    def refused_elsewhere(self, source_id: str) -> bool:
        """Whether the site says no under another name. The terms belong to the site; a consent
        belongs to the one source it was given for."""
        return any(
            ((check := self.latest_check(other)) and refuses(check))
            or self._own_rights(other)[0] is RightsStatus.RESTRICTED
            for other in self._neighbours[source_id]
        )

    def rights_of(self, source_id: str) -> tuple[RightsStatus, RightsScope]:
        return self._rights[source_id]

    @cached_property
    def _rights(self) -> dict[str, tuple[RightsStatus, RightsScope]]:
        return {source: self._site_rights(source) for source in self.sources}

    def _site_rights(self, source_id: str) -> tuple[RightsStatus, RightsScope]:
        """An approval holds until the site says no, under whatever name that was recorded. It
        does not come back by itself when the site changes its mind: only the owner approves."""
        own = self._own_rights(source_id)
        approved = own[0] is RightsStatus.APPROVED
        if approved and self.decisions[source_id][-1][0] > self._last_no(source_id):
            return own
        if self.refused_elsewhere(source_id):
            return RightsStatus.RESTRICTED, RightsScope.NONE
        return (RightsStatus.UNCLEAR, RightsScope.NONE) if approved else own

    def _last_no(self, source_id: str) -> int:
        """The latest event in which the site was refused or restricted under another name."""
        events = [0]
        for other in self._neighbours[source_id]:
            events += [event for event, check in self.checks.get(other, ()) if refuses(check)]
            events += [
                event
                for event, decision in self.decisions.get(other, ())
                if decision.status is RightsStatus.RESTRICTED
            ]
        return max(events)

    def _own_rights(self, source_id: str) -> tuple[RightsStatus, RightsScope]:
        checks, decisions = self.checks.get(source_id), self.decisions.get(source_id)
        return rights_status(checks[-1] if checks else None, decisions[-1] if decisions else None)


@dataclass(frozen=True)
class LedgerEvent:
    id: int
    kind: str
    actor: str
    note: str
    recorded_at: str


class KnownObservations(Protocol):
    """Looks up what is stored already, within the same transaction."""

    def stored(self, observation_id: str) -> Observation | None: ...

    def with_duplicate_key(self, key: str) -> tuple[str, ...]: ...

    def last_verification_day(self, source_id: str, host: str) -> str:
        """When the newest verification price of a shop or a page was seen, withdrawn or not.
        Empty when there is none."""


class PriceLedgerRepository(Protocol):
    def append(
        self,
        kind: str,
        actor: str,
        note: str,
        change: Callable[[LedgerState, KnownObservations], Changes],
        *,
        dry_run: bool = False,
    ) -> int | None:
        """Add what `change` returns, all of it or nothing, and return the event.

        Nobody else can write between reading the state and adding the rows. None: nothing was
        added, either because there was nothing new or because of `dry_run`, which checks every
        constraint and then takes everything back.
        """

    def state(self, as_of: int | None = None) -> LedgerState: ...

    def observations(
        self,
        as_of: int | None = None,
        *,
        spec_id: str | None = None,
        after: int = 0,
        or_seen_after: str = "",
    ) -> Iterator[Observation]:
        """In the order of specification and identifier, those of no known specification first;
        an empty `spec_id` asks for these alone. `after` skips older events, except for prices
        seen after the day `or_seen_after`."""

    def observation(self, observation_id: str) -> Observation:
        """Raises NotFoundError."""

    def observation_hashes(self, as_of: int | None = None) -> Iterator[str]: ...

    def release(self, release_id: str) -> Release:
        """With its prices and evidence. Raises NotFoundError."""

    def evidence_of(self, release_id: str) -> list[Observation]:
        """The observations a release counted."""

    def events(self) -> list[LedgerEvent]: ...

    def damage(self) -> list[str]:
        """What no longer matches the hash it was stored with, or breaks the file format."""
