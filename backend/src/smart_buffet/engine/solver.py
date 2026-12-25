"""Grouped bounded knapsack by dynamic programming.

It knows nothing about restaurants or money. It picks portions that maximise a score, within a
total weight and a cap per group, and answers for every weight up to the capacity in one run.

A `Knapsack` also answers "what if this one item were added, or required?" by combining the
tables it already has, instead of solving the whole problem again for each item.
"""

from __future__ import annotations

from collections.abc import Collection, Hashable, Iterable, Sequence
from dataclasses import dataclass
from typing import Any, NamedTuple

EPSILON = 1e-6  # đồng; only absorbs floating point noise
_IMPOSSIBLE = float("-inf")

# Linked list: (item id, portions, previous) or (None, left, right)
_Picks = tuple[Any, Any, Any] | None
# One way to use some room: (weight in steps, score, value)
_Option = tuple[int, float, float]
_SKIP: _Option = (0, 0.0, 0.0)


@dataclass(frozen=True, slots=True)
class Item:
    id: str
    group: Hashable
    value: float
    weight: int
    max_portions: int
    preference: float = 1.0


@dataclass(frozen=True, slots=True)
class Plan:
    """The best choice within some weight limit."""

    score: float
    value: float
    weight: int
    _picks: _Picks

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


# The rule for "better", everywhere below: higher score, then higher value. A full tie keeps what
# came first, so results are stable. It is written out inside the loops, not called, because they
# run it millions of times. An impossible entry is minus infinity in both columns, so anything
# possible beats it and it never beats anything.


class _Table(NamedTuple):
    """Best choice for each exact weight; the index is the weight in steps."""

    scores: list[float]
    values: list[float]
    picks: list[_Picks]

    def options(self, lowest: int = 0) -> list[_Option]:
        return [
            (weight, score, self.values[weight])
            for weight, score in enumerate(self.scores)
            if weight >= lowest and score != _IMPOSSIBLE
        ]


class _Best(NamedTuple):
    """Best result still reachable; the index is the weight already used, in steps."""

    scores: list[float]
    values: list[float]

    def from_nothing(self) -> float | None:
        return None if self.scores[0] == _IMPOSSIBLE else self.values[0]


def _impossible(size: int) -> _Table:
    return _Table([_IMPOSSIBLE] * size, [_IMPOSSIBLE] * size, [None] * size)


def _nothing_chosen(size: int) -> _Table:
    table = _impossible(size)
    table.scores[0] = table.values[0] = 0.0
    return table


def _nothing_left_to_choose(size: int) -> _Best:
    return _Best([0.0] * size, [0.0] * size)


def _portion_options(item: Item, step: int, decay: float) -> list[_Option]:
    """One option for each number of portions, starting at one."""
    options: list[_Option] = []
    gained = 0.0
    for count in range(1, item.max_portions + 1):
        gained += item.value * item.preference * decay ** (count - 1)
        options.append((count * (item.weight // step), gained, count * item.value))
    return options


def _add_item(
    table: _Table, item: Item, step: int, decay: float, required: bool = False
) -> _Table:
    # A required item has no "zero portions" option.
    result = (
        _impossible(len(table.scores))
        if required
        else _Table(table.scores.copy(), table.values.copy(), table.picks.copy())
    )
    scores, values, picks = result
    for count, (shift, gained, added) in enumerate(_portion_options(item, step, decay), 1):
        room = zip(table.scores, scores[shift:], strict=False)
        for source, (base, current) in enumerate(room):
            score = base + gained
            if score > current + EPSILON or (
                score >= current - EPSILON
                and table.values[source] + added > values[source + shift] + EPSILON
            ):
                scores[source + shift] = score
                values[source + shift] = table.values[source] + added
                picks[source + shift] = (item.id, count, table.picks[source])
    return result


def _add_group(table: _Table, group: _Table, lowest: int) -> _Table:
    size = len(table.scores)
    result = _impossible(size)
    scores, values, picks = result
    options = group.options(lowest)
    # Heaviest first: on a tie, earlier groups keep the room rather than the current one.
    for used in range(size - 1, -1, -1):
        base_score = table.scores[used]
        if base_score == _IMPOSSIBLE:
            continue
        base_value, base_picks = table.values[used], table.picks[used]
        for weight, gained, added in options:
            total = used + weight
            if total >= size:
                break
            score, current = base_score + gained, scores[total]
            if score > current + EPSILON or (
                score >= current - EPSILON and base_value + added > values[total] + EPSILON
            ):
                scores[total] = score
                values[total] = base_value + added
                picks[total] = (None, group.picks[weight], base_picks)
    return result


def _take_one(options: Iterable[_Option], after: _Best, size: int) -> _Best:
    """Best result when one of `options` is taken first, and then the best of `after`."""
    scores, values = [_IMPOSSIBLE] * size, [_IMPOSSIBLE] * size
    for weight, gained, added in options:
        room = zip(after.scores[weight:], scores, strict=False)
        for used, (rest, current) in enumerate(room):
            score = rest + gained
            if score > current + EPSILON or (
                score >= current - EPSILON
                and after.values[used + weight] + added > values[used] + EPSILON
            ):
                scores[used] = score
                values[used] = after.values[used + weight] + added
    return _Best(scores, values)


class Knapsack:
    """One table per group, filled once, then combined as often as needed.

    `floor` is a minimum weight for `floor_group`. Methods take it, as well as a capacity up to
    the one given here, because neither changes the tables. None as a result means that nothing
    satisfies the floor or the required item, which is not the same as a plan worth 0.
    """

    def __init__(
        self,
        items: Iterable[Item],
        capacity: int,
        *,
        step: int,
        group_cap: int | None = None,
        decay: float = 1.0,
        floor_group: Hashable = None,
        required_id: str | None = None,
    ) -> None:
        self._step = step
        self._decay = decay
        self._floor_group = floor_group
        self._size = max(0, capacity) // step + 1
        self._group_size = (
            self._size if group_cap is None else min(self._size, group_cap // step + 1)
        )
        self._members: dict[Hashable, list[Item]] = {}
        self._tables: dict[Hashable, _Table] = {}
        for item in items:
            self._members.setdefault(item.group, []).append(item)
            self._tables[item.group] = self._extended(
                self._tables, item, required=item.id == required_id
            )

    def plans(self, floor: int = 0, capacity: int | None = None) -> list[Plan | None]:
        """Best plan for every limit 0, step, 2*step, ... up to the capacity.

        Ties go to the lighter plan, then to the group listed first, then to the item listed
        first within a group.
        """
        table = self._merged(self._tables, floor, self._size_for(capacity))
        plans: list[Plan | None] = []
        best: Plan | None = None
        for weight, score in enumerate(table.scores):
            value = table.values[weight]
            if score != _IMPOSSIBLE and (
                best is None
                or score > best.score + EPSILON
                or (score >= best.score - EPSILON and value > best.value + EPSILON)
            ):
                best = Plan(score, value, weight * self._step, table.picks[weight])
            plans.append(best)
        return plans

    def value_adding_all(
        self, items: Iterable[Item], floor: int = 0, capacity: int | None = None
    ) -> float | None:
        """Value of the best plan when all of `items` are available as well."""
        tables = dict(self._tables)
        for item in items:
            tables[item.group] = self._extended(tables, item)
        size = self._size_for(capacity)
        options = self._merged(tables, floor, size).options()
        return _take_one(options, _nothing_left_to_choose(size), 1).from_nothing()

    def values_adding_each(
        self, items: Sequence[Item], floor: int = 0, capacity: int | None = None
    ) -> list[float | None]:
        """Value of the best plan with one more item available, for each item on its own."""
        rest = self._other_groups({item.group for item in items}, floor, self._size_for(capacity))
        nothing = _nothing_chosen(self._group_size)
        found = []
        for item in items:
            portions = [_SKIP, *_portion_options(item, self._step, self._decay)]
            after = _take_one(portions, rest[item.group], len(rest[item.group].scores))
            group = self._tables.get(item.group, nothing)
            found.append(_take_one(group.options(), after, 1).from_nothing())
        return found

    def values_requiring_each(
        self, ids: Collection[str], floor: int = 0, capacity: int | None = None
    ) -> dict[str, float | None]:
        """Value of the best plan with at least one portion of an item, for each id on its own."""
        wanted = {
            group: members
            for group, members in self._members.items()
            if any(item.id in ids for item in members)
        }
        rest = self._other_groups(wanted, floor, self._size_for(capacity))
        found: dict[str, float | None] = {}
        for group, members in wanted.items():
            # First what the items listed before each one can do, then back from the last item.
            before = [_nothing_chosen(self._group_size)]
            for item in members[:-1]:
                before.append(_add_item(before[-1], item, self._step, self._decay))
            after = rest[group]
            size = len(after.scores)
            for item, earlier in zip(reversed(members), reversed(before), strict=True):
                portions = _portion_options(item, self._step, self._decay)
                if item.id in ids:
                    with_item = _take_one(portions, after, size)
                    found[item.id] = _take_one(earlier.options(), with_item, 1).from_nothing()
                after = _take_one([_SKIP, *portions], after, size)
        return found

    # -- internals ---------------------------------------------------------------------------

    def _size_for(self, capacity: int | None) -> int:
        if capacity is None:
            return self._size
        return min(self._size, max(0, capacity) // self._step + 1)

    def _extended(
        self, tables: dict[Hashable, _Table], item: Item, required: bool = False
    ) -> _Table:
        if item.weight <= 0 or item.weight % self._step:
            raise ValueError("item weight must be a positive multiple of the step")
        table = tables.get(item.group) or _nothing_chosen(self._group_size)
        return _add_item(table, item, self._step, self._decay, required)

    def _lowest(self, group: Hashable, floor: int) -> int:
        return -(-floor // self._step) if floor > 0 and group == self._floor_group else 0

    def _with_floor_group(
        self, tables: dict[Hashable, _Table], floor: int
    ) -> dict[Hashable, _Table]:
        """The floor applies even when no item belongs to that group."""
        if floor <= 0 or self._floor_group in tables:
            return tables
        return {**tables, self._floor_group: _nothing_chosen(self._group_size)}

    def _merged(self, tables: dict[Hashable, _Table], floor: int, size: int) -> _Table:
        merged = _nothing_chosen(size)
        for group, table in self._with_floor_group(tables, floor).items():
            merged = _add_group(merged, table, self._lowest(group, floor))
        return merged

    def _other_groups(
        self, wanted: Collection[Hashable], floor: int, size: int
    ) -> dict[Hashable, _Best]:
        """For each wanted group: what all the others add, by weight the group itself uses."""
        tables = dict(self._with_floor_group(self._tables, floor))
        for group in wanted:
            tables.setdefault(group, _nothing_chosen(self._group_size))
        after = [_nothing_left_to_choose(size)]
        for group in reversed(tables):
            options = tables[group].options(self._lowest(group, floor))
            after.append(_take_one(options, after[-1], size))
        after.pop()  # that one includes every group

        found: dict[Hashable, _Best] = {}
        before = _nothing_chosen(size)
        for group, table in tables.items():
            later, lowest = after.pop(), self._lowest(group, floor)
            if group in wanted:
                others = _take_one(before.options(), later, min(size, self._group_size))
                # Using less of the floor group than the floor is not allowed.
                for used in range(min(lowest, len(others.scores))):
                    others.scores[used] = others.values[used] = _IMPOSSIBLE
                found[group] = others
            before = _add_group(before, table, lowest)
        return found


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
    """`Knapsack.plans` for a problem nothing else will be asked about."""
    knapsack = Knapsack(
        items,
        capacity,
        step=step,
        group_cap=group_cap,
        decay=decay,
        floor_group=floor_group,
        required_id=required_id,
    )
    return knapsack.plans(floor)


def heaviest_fill(items: Iterable[Item], capacity: int, *, step: int, group_cap: int) -> int:
    """Most weight that fits. Values play no part, so it only tracks which weights are possible.

    A set of weights is one integer: bit w tells whether w steps can be reached exactly.
    """
    size = max(0, capacity) // step
    group_mask = (1 << (min(size, group_cap // step) + 1)) - 1
    groups: dict[Hashable, int] = {}
    for item in items:
        without = reachable = groups.get(item.group, 1)
        for count in range(1, item.max_portions + 1):
            reachable |= without << (count * (item.weight // step))
        groups[item.group] = reachable & group_mask

    total = 1
    for reachable in groups.values():
        merged = 0
        for weight in range(reachable.bit_length()):
            if reachable >> weight & 1:
                merged |= total << weight
        total = merged & ((1 << (size + 1)) - 1)
    return (total.bit_length() - 1) * step
