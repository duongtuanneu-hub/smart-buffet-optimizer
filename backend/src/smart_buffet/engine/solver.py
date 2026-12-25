"""Grouped bounded knapsack by dynamic programming.

It knows nothing about restaurants or money. It picks portions that maximise a score, within a
total weight and a cap per group, and answers for every weight up to the capacity in one run.
"""

from __future__ import annotations

from collections.abc import Hashable, Iterable, Sequence
from dataclasses import dataclass
from typing import NamedTuple

EPSILON = 1e-6  # đồng; only absorbs floating point noise


@dataclass(frozen=True, slots=True)
class Item:
    id: str
    group: Hashable
    value: float
    weight: int
    max_portions: int
    preference: float = 1.0


class _Cell(NamedTuple):
    score: float
    value: float
    picks: tuple | None  # linked list: (item id, portions, previous) or (None, left, right)


@dataclass(frozen=True, slots=True)
class Plan:
    """The best choice within some weight limit."""

    score: float
    value: float
    weight: int
    _picks: tuple | None

    def portions(self) -> dict[str, int]:
        found: dict[str, int] = {}
        stack = [self._picks]
        while stack:
            node = stack.pop()
            if node is None:
                continue
            first, second, rest = node
            if first is None:
                stack.append(second)
            else:
                found[first] = second
            stack.append(rest)
        return found


_EMPTY = _Cell(0.0, 0.0, None)


def _beats(score: float, value: float, current: _Cell | Plan | None) -> bool:
    """Higher score, then higher value. A full tie keeps what came first, so results are stable."""
    if current is None or score > current.score + EPSILON:
        return True
    return score >= current.score - EPSILON and value > current.value + EPSILON


def _fill_group(
    items: Sequence[Item], limit: int, step: int, decay: float, required_id: str | None
) -> list[_Cell | None]:
    cells: list[_Cell | None] = [None] * (limit + 1)
    cells[0] = _EMPTY
    for item in items:
        width = item.weight // step
        # A required dish has no "zero portions" option.
        updated: list[_Cell | None] = (
            [None] * (limit + 1) if item.id == required_id else cells.copy()
        )
        gained = 0.0
        for count in range(1, item.max_portions + 1):
            gained += item.value * item.preference * decay ** (count - 1)
            added = count * item.value
            for weight in range(count * width, limit + 1):
                source = cells[weight - count * width]
                if source is None:
                    continue
                score, value = source.score + gained, source.value + added
                if _beats(score, value, updated[weight]):
                    updated[weight] = _Cell(score, value, (item.id, count, source.picks))
        cells = updated
    return cells


def solve(
    items: Iterable[Item],
    capacity: int,
    *,
    step: int,
    group_cap: int | None = None,
    decay: float = 1.0,
    floor_group: Hashable = None,
    floor: int = 0,
    required_id: str | None = None,
) -> list[Plan | None]:
    """Best plan for every limit 0, step, 2*step, ... up to `capacity`.

    None means nothing satisfies the floor or the required dish within that limit, which is not
    the same as a plan worth 0. Ties go to the lighter plan, then to the group listed first,
    then to the dish listed first within a group.
    """
    groups: dict[Hashable, list[Item]] = {}
    for item in items:
        if item.weight <= 0 or item.weight % step:
            raise ValueError("item weight must be a positive multiple of the step")
        groups.setdefault(item.group, []).append(item)

    size = max(0, capacity) // step
    limit = size if group_cap is None else min(size, group_cap // step)
    table: list[_Cell | None] = [None] * (size + 1)
    table[0] = _EMPTY
    if floor > 0:
        groups.setdefault(floor_group, [])

    for group, members in groups.items():
        part = _fill_group(members, limit, step, decay, required_id)
        lowest = -(-floor // step) if floor > 0 and group == floor_group else 0
        options = [(w, c) for w, c in enumerate(part) if c is not None and w >= lowest]
        merged: list[_Cell | None] = [None] * (size + 1)
        # Heaviest first: on a tie, earlier groups keep the room rather than the current one.
        for used in range(size, -1, -1):
            base = table[used]
            if base is None:
                continue
            for weight, extra in options:
                total = used + weight
                if total > size:
                    break
                score, value = base.score + extra.score, base.value + extra.value
                if _beats(score, value, merged[total]):
                    merged[total] = _Cell(score, value, (None, extra.picks, base.picks))
        table = merged

    plans: list[Plan | None] = []
    best: Plan | None = None
    for weight, cell in enumerate(table):
        if cell is not None and _beats(cell.score, cell.value, best):
            best = Plan(cell.score, cell.value, weight * step, cell.picks)
        plans.append(best)
    return plans
