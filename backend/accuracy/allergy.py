"""Part 3: can a dish with a declared, unverified or unanswered allergen reach a menu?

Every combination of answers is enumerated for small menus, so within that scope this is a
complete check, not a sample. It says nothing about whether a restaurant's answers are true.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Iterator, Sequence
from fractions import Fraction
from itertools import combinations, product
from typing import Any

from accuracy.algorithm import MAX_EXAMPLES, TOLERANCE
from accuracy.reference import MADE_OF, portion
from smart_buffet.modules.optimizer.engine.domain.policy import (
    DEFAULT_POLICY,
    EatingStyle,
    Scenario,
)
from smart_buffet.modules.optimizer.engine.domain.profile import DinerProfile
from smart_buffet.modules.optimizer.engine.use_cases.eligibility import Eligibility, Menu
from smart_buffet.modules.optimizer.engine.use_cases.evaluation import Evaluator
from smart_buffet.shared.models import (
    AllergenGroup,
    AllergenStatus,
    Dish,
    DishGroup,
    PriceReference,
    Provenance,
)

# None: the dish says nothing at all about the allergen.
ANSWERS: tuple[AllergenStatus | None, ...] = (None, *AllergenStatus)
SHELLFISH, MILK = AllergenGroup.CRUSTACEANS, AllergenGroup.MILK
MENU_GROUPS = (DishGroup.CRUSTACEAN, DishGroup.MEAT, DishGroup.VEGETABLE)
CAPACITY_G, PRICE = 450, 60_000


def may_be_served(dish: Dish, declared: Iterable[AllergenGroup]) -> bool:
    """The oracle. D-58: nothing overrides what a dish is made of. D-16: silence means no."""
    return all(
        MADE_OF.get(dish.group) is not allergen
        and dish.allergens.get(allergen) is AllergenStatus.NOT_REPORTED
        for allergen in declared
    )


def _dish(name: str, group: DishGroup, answers: dict[AllergenGroup, AllergenStatus | None]) -> Dish:
    return Dish(
        id=name,
        name=name,
        group=group,
        # Dear for its weight, and light: whatever is allowed in belongs in the best menu.
        price=PriceReference(1_000_000, Provenance.ASSUMPTION),
        portion_g=40,
        allergens={allergen: said for allergen, said in answers.items() if said is not None},
    )


def one_dish_menus() -> Iterator[tuple[tuple[Dish, ...], frozenset[AllergenGroup]]]:
    """Each group, each one or two of the 14 allergens declared, each answer to them."""
    for group in DishGroup:
        for size in (1, 2):
            for declared in combinations(AllergenGroup, size):
                for answers in product(ANSWERS, repeat=size):
                    said = dict(zip(declared, answers, strict=True))
                    yield (_dish("d0", group, said),), frozenset(declared)


def small_menus(size: int) -> Iterator[tuple[tuple[Dish, ...], frozenset[AllergenGroup]]]:
    """`size` dishes of different groups, two allergens, each answer, each set of declarations."""
    for answers in product(ANSWERS, repeat=2 * size):
        dishes = tuple(
            _dish(f"d{n}", MENU_GROUPS[n], {SHELLFISH: answers[2 * n], MILK: answers[2 * n + 1]})
            for n in range(size)
        )
        for declared in ((SHELLFISH,), (MILK,), (SHELLFISH, MILK)):
            yield dishes, frozenset(declared)


def check_menu(
    counts: Counter[str],
    examples: list[dict[str, Any]],
    evaluator: Evaluator,
    dishes: Sequence[Dish],
    declared: frozenset[AllergenGroup],
    styles: Sequence[EatingStyle],
) -> None:
    profile = DinerProfile(CAPACITY_G, declared)
    allowed = {dish.id for dish in dishes if may_be_served(dish, declared)}
    counts["assignments"] += 1
    counts["dishes_that_must_stay_out"] += len(dishes) - len(allowed)
    for style in styles:
        result = evaluator.evaluate(dishes, PRICE, profile, style)
        served = {item.dish.id for item in result.items}
        # The value shown must not count a forbidden dish either, even if no menu names it.
        worth = sum(
            (3 * portion(dish, Scenario.BASE, DEFAULT_POLICY, False)[0])
            for dish in dishes
            if dish.id in allowed
        )
        counts["menus"] += 1
        found = Counter(
            forbidden_dish_served=len(served - allowed),
            allowed_dish_left_out=len(allowed - served),
            value_counts_other_dishes=abs(Fraction(result.value.base) - worth) > TOLERANCE,
        )
        counts.update(found)
        if found.total() and len(examples) < MAX_EXAMPLES:
            examples.append(
                {
                    "style": style.value,
                    "declared": sorted(declared),
                    "served": sorted(served),
                    "allowed": sorted(allowed),
                    "answers": {
                        f"{d.id} ({d.group.value})": {
                            k.value: v.value for k, v in d.allergens.items()
                        }
                        for d in dishes
                    },
                }
            )


def check_gate(counts: Counter[str], dishes: Sequence[Dish], declared: frozenset[Any]) -> None:
    """The filter alone, which is quick enough for every pair of allergens."""
    menu = Menu.for_diner(dishes, DinerProfile(CAPACITY_G, declared))
    let_in = {dish.id for dish in menu.dishes(Eligibility.ELIGIBLE)}
    allowed = {dish.id for dish in dishes if may_be_served(dish, declared)}
    counts["assignments"] += 1
    counts["forbidden_dish_let_in"] += len(let_in - allowed)
    counts["allowed_dish_kept_out"] += len(allowed - let_in)


def measure(thorough: bool = False, evaluator: Evaluator | None = None) -> dict[str, Any]:
    evaluator = evaluator or Evaluator()
    gate: Counter[str] = Counter()
    for dishes, declared in one_dish_menus():
        check_gate(gate, dishes, declared)

    menus: Counter[str] = Counter()
    examples: list[dict[str, Any]] = []
    size = 3 if thorough else 2
    for dishes, declared in small_menus(size):
        check_menu(menus, examples, evaluator, dishes, declared, tuple(EatingStyle))
    names = ("forbidden_dish_served", "allowed_dish_left_out", "value_counts_other_dishes")
    failures = gate["forbidden_dish_let_in"] + gate["allowed_dish_kept_out"]
    return {
        "scope": {
            "filter": "1 món x 8 nhóm x mọi cách khai 1 hoặc 2 trong 14 dị nguyên x 5 câu trả lời",
            "whole_engine": (
                f"{size} món ({', '.join(MENU_GROUPS[:size])}) x 5 câu trả lời cho mỗi dị nguyên "
                "(crustaceans, milk) x 3 bộ dị ứng khai báo x 3 cách ăn"
            ),
        },
        "filter": {
            name: gate[name]
            for name in ("assignments", "forbidden_dish_let_in", "allowed_dish_kept_out")
        },
        "whole_engine": {
            name: menus[name]
            for name in ("assignments", "menus", "dishes_that_must_stay_out", *names)
        },
        "failures": failures + sum(menus[name] for name in names),
        "examples": examples,
    }
