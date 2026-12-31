import itertools
import random
import unittest

from smart_buffet.modules.optimizer.engine.use_cases.solver import Item, solve
from tests.support import VECTORS


def brute_force(items, capacity, cap, decay, floor_group, floor):
    """Independent oracle: tries every combination. Returns (score, value, weight) or None."""
    best = None
    for counts in itertools.product(*(range(item.max_portions + 1) for item in items)):
        chosen = [(i, n) for i, n in zip(items, counts, strict=True) if n]
        per_group = {}
        for item, count in chosen:
            per_group[item.group] = per_group.get(item.group, 0) + item.weight * count
        weight = sum(per_group.values())
        if weight > capacity or any(w > cap for w in per_group.values()):
            continue
        if per_group.get(floor_group, 0) < floor:
            continue
        score = sum(i.value * i.preference * sum(decay**k for k in range(n)) for i, n in chosen)
        value = sum(i.value * n for i, n in chosen)
        key = (round(score, 6), round(value, 6), -weight)
        if best is None or key > best:
            best = key
    return None if best is None else (best[0], best[1], -best[2])


def solve_vector(vector):
    given = vector["input"]
    mode, floor = given["mode"], given.get("group_floor") or {}
    items = [
        Item(
            d["id"],
            d["group"],
            d["value_vnd"],
            d["edible_g"],
            d["max_portions"],
            (d["stars"] / 3) ** mode.get("s", 0),
        )
        for d in given["dishes"]
    ]
    return solve(
        items,
        given["capacity_g"],
        step=5,
        group_cap=given["group_cap_g"],
        decay=mode.get("r", 1.0),
        floor_group=floor.get("group"),
        floor=floor.get("min_g", 0),
    )[-1]


class ResearchVectors(unittest.TestCase):
    def test_knapsack_vectors(self):
        kinds = {"knapsack", "edge", "tie", "balanced", "personalized"}
        vectors = [v for v in VECTORS.values() if v["category"] in kinds]
        self.assertEqual(len(vectors), 19)
        for vector in vectors:
            with self.subTest(vector["id"], title=vector["title"]):
                expected, plan = vector["expected"], solve_vector(vector)
                if not expected["feasible"]:
                    self.assertIsNone(plan)
                    continue
                self.assertEqual(plan.portions(), expected["menu"])
                self.assertAlmostEqual(plan.value, expected["retail_value_vnd"])
                self.assertAlmostEqual(plan.score, expected["optimal_score"])
                self.assertEqual(plan.weight, expected["total_edible_g"])


class AgainstBruteForce(unittest.TestCase):
    def check(self, plan, expected, items):
        if expected is None:
            self.assertIsNone(plan)
            return
        self.assertAlmostEqual(plan.score, expected[0], places=4)
        self.assertAlmostEqual(plan.value, expected[1], places=4)
        self.assertEqual(plan.weight, expected[2])
        by_id, picked = {item.id: item for item in items}, plan.portions()
        self.assertEqual(sum(by_id[i].weight * n for i, n in picked.items()), plan.weight)
        self.assertAlmostEqual(sum(by_id[i].value * n for i, n in picked.items()), plan.value)
        self.assertTrue(all(n <= by_id[i].max_portions for i, n in picked.items()))

    def test_random_menus(self):
        rng = random.Random(20261225)
        infeasible = 0
        for case in range(400):
            items = [
                Item(
                    str(n),
                    rng.choice("ABC"),
                    rng.randint(1, 200),
                    5 * rng.randint(1, 16),
                    rng.randint(1, 3),
                    rng.choice([1 / 3, 1, 5 / 3]),
                )
                for n in range(rng.randint(1, 5))
            ]
            capacity, cap = 5 * rng.randint(0, 50), 5 * rng.randint(4, 40)
            decay, floor = rng.choice([1.0, 0.8, 0.6]), rng.choice([0, 0, 40])
            plans = solve(
                items, capacity, step=5, group_cap=cap, decay=decay, floor_group="A", floor=floor
            )
            # One run must answer every smaller capacity too.
            for limit in {capacity, capacity // 2 // 5 * 5}:
                with self.subTest(case=case, limit=limit):
                    expected = brute_force(items, limit, cap, decay, "A", floor)
                    infeasible += expected is None
                    self.check(plans[limit // 5], expected, items)
        self.assertGreater(infeasible, 10, "the floor must be exercised")

    def test_required_dish(self):
        items = [Item("a", "x", 100, 50, 3), Item("b", "x", 10, 50, 1)]
        self.assertEqual(solve(items, 100, step=5)[-1].portions(), {"a": 2})
        forced = solve(items, 100, step=5, required_id="b")
        self.assertEqual(forced[-1].portions(), {"a": 1, "b": 1})
        self.assertIsNone(forced[5], "50 g does not fit in 25 g")

    def test_ties_go_to_what_is_listed_first(self):
        for groups in ("xx", "xy"):
            items = [
                Item(name, group, 100, 50, 1) for name, group in zip("ab", groups, strict=True)
            ]
            for order in (items, items[::-1]):
                with self.subTest(groups=groups, first=order[0].id):
                    self.assertEqual(solve(order, 50, step=5)[-1].portions(), {order[0].id: 1})

    def test_weightless_portion_is_rejected(self):
        with self.assertRaises(ValueError):
            solve([Item("a", "x", 1, 0, 1)], 100, step=5)
