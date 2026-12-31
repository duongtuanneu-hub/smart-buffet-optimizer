"""Time and memory of the advisor on large synthetic menus, printed as a Markdown table.

    cd backend && PYTHONPATH=src python3 -m benchmarks.benchmark_engine

Only the public API is used, so pointing PYTHONPATH at another version measures that version.
The menus are made up: they say how long an answer takes, nothing about any restaurant.
"""

from __future__ import annotations

import argparse
import platform
import random
import signal
import time
import tracemalloc
from collections.abc import Callable
from functools import partial
from types import FrameType

from smart_buffet.modules.menu.memory import InMemoryRestaurants
from smart_buffet.modules.menu.models import Restaurant
from smart_buffet.modules.optimizer.engine.domain.profile import DinerProfile
from smart_buffet.modules.optimizer.service import TicketAdvisor, TicketRequest
from smart_buffet.shared.models import (
    AllergenGroup,
    AllergenStatus,
    Dish,
    DishGroup,
    PriceReference,
    Provenance,
    TicketTier,
)

DECLARED = AllergenGroup.SESAME  # no dish group contains it by nature
MISSING_PRICE_SHARE = 0.03


def synthetic_restaurant(dish_count: int, unverified_share: float, seed: int = 15) -> Restaurant:
    """Same arguments, same menu. The groups take turns, so all eight are present."""
    rng = random.Random(f"{seed}/{dish_count}/{unverified_share}")
    groups = list(DishGroup)
    order = rng.sample(range(dish_count), dish_count)
    unverified = set(order[: round(dish_count * unverified_share)])
    # From the other end: a dish without a price is not "unverified", it has no value at all.
    unpriced = set(order[dish_count - round(dish_count * MISSING_PRICE_SHARE) :])

    def price() -> PriceReference:
        return PriceReference(rng.randrange(20_000, 900_000, 1000), Provenance.ASSUMPTION)

    dishes = tuple(
        Dish(
            id=f"d{n}",
            name=f"Dish {n}",
            group=groups[n % len(groups)],
            price=None if n in unpriced else price(),
            portion_g=rng.randrange(20, 201, 5),
            edible_ratio=rng.choice([0.35, 0.5, 0.8, 1.0]),
            allergens={} if n in unverified else {DECLARED: AllergenStatus.NOT_REPORTED},
            precooked_price=price() if rng.random() < 0.1 else None,
            max_portions=rng.choice([None, None, None, 1, 2]),
        )
        for n in range(dish_count)
    )
    tier = TicketTier("t", "Ticket", 400_000, tuple(dish.id for dish in dishes))
    return Restaurant("r", "Synthetic", dishes, (tier,), is_sample=True)


class _TooSlow(Exception):
    pass


def _give_up(signum: int, frame: FrameType | None) -> None:
    raise _TooSlow


def bounded(run: Callable[[], str], limit_s: int) -> str:
    """The result of `run`, or ">N s" when it takes longer. Needs a POSIX system."""
    signal.signal(signal.SIGALRM, _give_up)
    signal.alarm(limit_s)
    try:
        return run()
    except _TooSlow:
        return f">{limit_s} s"
    finally:
        signal.alarm(0)


def best_time(action: Callable[[], object], repeat: int) -> str:
    """The fastest of several runs: the one least disturbed by the rest of the machine."""
    times = []
    for _ in range(repeat):
        started = time.perf_counter()
        action()
        times.append(time.perf_counter() - started)
    return f"{min(times) * 1000:.0f} ms"


def peak_memory(action: Callable[[], object]) -> str:
    """Tracing slows everything down, so this is never timed."""
    tracemalloc.start()
    try:
        action()
        return f"{tracemalloc.get_traced_memory()[1] / 1e6:.2f} MB"
    finally:
        tracemalloc.stop()


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark the engine on synthetic menus.")
    parser.add_argument("--dishes", type=int, nargs="+", default=[30, 100, 200, 500])
    parser.add_argument("--unverified", type=float, nargs="+", default=[0.0, 0.2, 0.5])
    parser.add_argument("--capacity", type=int, nargs="+", default=[450, 800])
    parser.add_argument("--repeat", type=int, default=3)
    parser.add_argument("--limit", type=int, default=60, help="seconds allowed per measurement")
    parser.add_argument("--no-memory", action="store_true")
    options = parser.parse_args()

    print(f"Python {platform.python_version()}, {platform.system()} {platform.machine()}\n")
    print("| dishes | unverified | capacity | styles | advise | styles peak | advise peak |")
    print("|---:|---:|---:|---:|---:|---:|---:|")
    for count in options.dishes:
        for share in options.unverified:
            advisor = TicketAdvisor(InMemoryRestaurants((synthetic_restaurant(count, share),)))
            for capacity in options.capacity:
                profile = DinerProfile(capacity, frozenset({DECLARED}))
                request = TicketRequest("r", "t", profile)
                cells = [f"{count}", f"{share:.0%}", f"{capacity} g"]
                actions: tuple[Callable[[], object], ...] = (
                    partial(advisor.evaluate_styles, request),
                    partial(advisor.advise, request),
                )
                runs = [partial(best_time, action, options.repeat) for action in actions]
                if not options.no_memory:
                    runs += [partial(peak_memory, action) for action in actions]
                cells += [bounded(run, options.limit) for run in runs]
                cells += ["-"] * (7 - len(cells))
                print("| " + " | ".join(cells) + " |", flush=True)


if __name__ == "__main__":
    main()
