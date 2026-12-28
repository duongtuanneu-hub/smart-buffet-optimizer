"""What the price use cases need from storage. SQLite implements it; so could PostgreSQL."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass, field
from functools import cached_property
from typing import Protocol

from smart_buffet.domain.price_ledger import (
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

    def restricted_neighbours(self, source_id: str) -> list[str]:
        """Sources on the same site that may not be used: the terms belong to the site."""
        return [
            other
            for other in self._neighbours[source_id]
            if self._own_rights(other)[0] is RightsStatus.RESTRICTED
        ]

    def rights_of(self, source_id: str) -> tuple[RightsStatus, RightsScope]:
        """A site that was restricted stays so under another name, until the owner decides anew."""
        decisions = self.decisions.get(source_id)
        decided = decisions[-1][0] if decisions else 0
        for other in self.restricted_neighbours(source_id):
            known = (*self.checks.get(other, ())[-1:], *self.decisions.get(other, ())[-1:])
            if max(event for event, _ in known) > decided:
                return RightsStatus.RESTRICTED, RightsScope.NONE
        return self._own_rights(source_id)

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
        self, as_of: int | None = None, *, spec_id: str | None = None, after: int = 0
    ) -> Iterator[Observation]:
        """In the order of specification and identifier; `after` skips older events."""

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
