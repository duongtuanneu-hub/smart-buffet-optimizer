"""Command line front end, the first way to use the product from end to end."""

from __future__ import annotations

import argparse
import json
import logging
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from app.core.settings import HOST, Settings
from app.modules.menu.json_catalog import Catalog, load_catalog, load_demo_catalog
from app.modules.menu.limits import MAX_BYTES
from app.modules.menu.memory import InMemoryRestaurants
from app.modules.menu.models import Restaurant
from app.modules.menu.service import MenuEditor
from app.modules.optimizer import presentation as show
from app.modules.optimizer.engine.domain.policy import DEFAULT_POLICY, EatingStyle
from app.modules.optimizer.engine.domain.profile import DinerProfile
from app.modules.optimizer.engine.use_cases.evaluation import MealAssumptions
from app.modules.optimizer.engine.use_cases.questions import GENERAL_TOPICS, QuestionTopic
from app.modules.optimizer.service import Changes, TicketAdvisor, TicketRequest
from app.modules.profile_qa.service import record_allergen_answer
from app.shared.errors import SmartBuffetError, ValidationError
from app.shared.models import AllergenGroup, AllergenStatus, TicketTier, name_key

DEFAULT_CAPACITY_G = 450
LIKED_STARS = 5
STYLES = [style.value for style in EatingStyle]
ANSWERS = {
    "co": AllergenStatus.CONTAINS,
    "khong": AllergenStatus.NOT_REPORTED,
    "khong-ro": AllergenStatus.UNANSWERED,
}


def build_parser() -> argparse.ArgumentParser:
    policy = DEFAULT_POLICY
    parser = argparse.ArgumentParser(
        prog="smart-buffet", description="Vé buffet này có đáng với bạn không?"
    )
    parser.add_argument("--catalog", type=Path, help="file JSON; bỏ trống thì dùng dữ liệu mẫu")
    parser.add_argument("--verbose", action="store_true", help="ghi log ra stderr")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="nhà hàng, vé, món và người ăn mẫu")

    diner = argparse.ArgumentParser(add_help=False)
    diner.add_argument("--diner", help="mã người ăn mẫu")
    diner.add_argument(
        "--capacity",
        type=int,
        metavar="GRAM",
        help=f"sức ăn, {policy.min_capacity_g} đến {policy.max_capacity_g}; "
        f"mặc định {DEFAULT_CAPACITY_G}, là giả định",
    )
    diner.add_argument(
        "--allergen", action="append", default=[], choices=[a.value for a in AllergenGroup]
    )
    diner.add_argument("--avoid", action="append", default=[], metavar="MÓN", help="món không ăn")
    diner.add_argument("--like", action="append", default=[], metavar="MÓN", help="món thích")
    diner.add_argument(
        "--rate", action="append", default=[], metavar="MÓN=SAO", help="mức yêu thích, 1 đến 5 sao"
    )
    diner.add_argument(
        "--answer",
        action="append",
        default=[],
        metavar=f"MÓN:CHẤT={'|'.join(ANSWERS)}",
        help="câu trả lời của nhà hàng về dị ứng, chỉ dùng cho lần chạy này; "
        "chạy lại với câu trả lời mới để biết nên hỏi gì tiếp",
    )
    diner.add_argument(
        "--answered",
        action="append",
        default=[],
        choices=[topic.value for topic in GENERAL_TOPICS],
        help="câu hỏi chung đã hỏi rồi, không nhắc lại",
    )
    diner.add_argument("--style", choices=STYLES, help=f"mặc định {policy.default_style}")
    diner.add_argument("--max-portions", type=int, help="số phần tối đa mỗi món")
    diner.add_argument("--precooked", action="store_true", help="hải sản là hàng hấp sẵn")
    diner.add_argument("--json", action="store_true")

    ticket = argparse.ArgumentParser(add_help=False)
    ticket.add_argument("--restaurant", default="mau")
    ticket.add_argument("--tier", default="premium")

    evaluate = commands.add_parser("evaluate", parents=[ticket, diner], help="đánh giá một vé")
    evaluate.add_argument("--explain", action="store_true", help="phân tích chuyên sâu")

    compare = commands.add_parser("compare", parents=[ticket, diner], help="so hai hạng vé")
    compare.add_argument("--with-tier", default="standard")

    what_if = commands.add_parser("what-if", parents=[ticket, diner], help="thử thay đổi")
    what_if.add_argument("--to-capacity", type=int, metavar="GRAM")
    what_if.add_argument("--to-price", type=int, metavar="ĐỒNG", help="giá phải trả")
    what_if.add_argument("--to-style", choices=STYLES)
    what_if.add_argument("--to-rate", action="append", default=[], metavar="MÓN=SAO")
    what_if.add_argument("--to-max-portions", type=int)
    what_if.add_argument("--to-precooked", action=argparse.BooleanOptionalAction)

    own = commands.add_parser("evaluate-csv", parents=[diner], help="đánh giá thực đơn của bạn")
    own.add_argument("--file", type=Path, required=True)
    own.add_argument("--price", type=int, required=True, metavar="ĐỒNG", help="giá niêm yết")
    own.add_argument("--tax", type=float, default=0, metavar="%%")
    own.add_argument("--surcharge", type=float, default=0, metavar="%%")
    own.add_argument("--explain", action="store_true", help="phân tích chuyên sâu")

    commands.add_parser("serve", help="chạy API trên máy này; mở /docs để thử")
    return parser


def _serve() -> None:
    """Listens on this computer only. Settings come from the environment (settings.py)."""
    try:
        import uvicorn

        from app.main import create_app
    except ModuleNotFoundError as error:
        raise ValidationError("serve", f"needs a library that is missing: {error.name}") from None
    settings = Settings.from_env()
    logging.getLogger().setLevel(settings.log_level)
    where: dict[str, Any]
    if settings.gateway_socket is not None:
        where = {"uds": str(settings.gateway_socket)}
        print("Core chỉ nhận kết nối từ gateway", flush=True)
    else:
        where = {"host": HOST, "port": settings.port}
        print(f"Mở http://{HOST}:{settings.port}/docs (Ctrl+C để dừng)")
    # The access log would write down whatever people type into an address.
    uvicorn.run(
        create_app(settings),
        **where,
        access_log=False,
        log_config=None,
        proxy_headers=False,
        server_header=False,
    )


def _dish_ids(restaurant: Restaurant, mentioned: Sequence[str]) -> list[str]:
    """People type names; ids work too. An unknown one passes through and is rejected later."""
    found = []
    for text in mentioned:
        ids = {
            d.id for d in restaurant.dishes if d.id == text or name_key(d.name) == name_key(text)
        }
        if len(ids) > 1:
            # Guessing could leave a dish the diner cannot eat on the menu.
            raise ValidationError("dish", "is the id of one dish and the name of another")
        found.append(ids.pop() if ids else text)
    return found


def _stars(
    restaurant: Restaurant, rated: Sequence[str], liked: Sequence[str] = ()
) -> dict[str, int]:
    """`--rate "MÓN=SAO"`; a rating wins over a plain `--like`."""
    stars = dict.fromkeys(_dish_ids(restaurant, liked), LIKED_STARS)
    for text in rated:
        dish, _, value = text.rpartition("=")
        if value.strip() not in {"1", "2", "3", "4", "5"}:
            raise ValidationError("rate", "must look like MÓN=1 to MÓN=5")
        stars[_dish_ids(restaurant, [dish.strip()])[0]] = int(value)
    return stars


def _record_answers(
    args: argparse.Namespace, restaurants: InMemoryRestaurants, restaurant: Restaurant
) -> Restaurant:
    """What the restaurant said, for this run only."""
    for text in args.answer:
        question, _, answer = text.rpartition("=")
        dish, _, group = question.rpartition(":")
        if answer not in ANSWERS or group not in set(AllergenGroup):
            raise ValidationError("answer", f"must look like MÓN:CHẤT={'|'.join(ANSWERS)}")
        dish_id = _dish_ids(restaurant, [dish.strip()])[0]
        asked = restaurant.dish(dish_id)
        record_allergen_answer(
            restaurants,
            restaurant.id,
            dish_id,
            AllergenGroup(group),
            ANSWERS[answer],
            asked_name=asked.name,
            asked_group=asked.group,
        )
    return restaurants.get(restaurant.id)


def _warn_about_unused_stars(args: argparse.Namespace) -> None:
    named = [EatingStyle(s) for s in (args.style, getattr(args, "to_style", None)) if s]
    styles = named or [DEFAULT_POLICY.default_style]
    rated = args.like or args.rate or getattr(args, "to_rate", None)
    if rated and not any(DEFAULT_POLICY.styles[s].preference_strength for s in styles):
        print(
            "Lưu ý: mức yêu thích chỉ tác động tới cách ăn theo sở thích (--style personalized).",
            file=sys.stderr,
        )


def _profile(args: argparse.Namespace, catalog: Catalog, restaurant: Restaurant) -> DinerProfile:
    capacity, allergens = DEFAULT_CAPACITY_G, set(args.allergen)
    if args.diner:
        sample = next((d for d in catalog.sample_diners if d.id == args.diner), None)
        if sample is None:
            raise ValidationError("diner", "is not in the catalogue")
        capacity = sample.capacity_g
        allergens |= sample.allergens  # declaring more never drops one
    return DinerProfile(
        capacity_g=capacity if args.capacity is None else args.capacity,
        allergens=frozenset(allergens),
        avoided_dish_ids=frozenset(_dish_ids(restaurant, args.avoid)),
        stars=_stars(restaurant, args.rate, args.like),
    )


def _request(
    args: argparse.Namespace, catalog: Catalog, restaurant: Restaurant, tier: str
) -> TicketRequest:
    request = TicketRequest(
        restaurant_id=restaurant.id,
        tier_id=tier,
        profile=_profile(args, catalog, restaurant),
        style=EatingStyle(args.style) if args.style else None,
        assumptions=MealAssumptions(args.precooked, args.max_portions),
        answered=frozenset(QuestionTopic(topic) for topic in args.answered),
    )
    _warn_about_unused_stars(args)
    return request


def _print(args: argparse.Namespace, data: dict[str, Any], text: str) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2) if args.json else text)


def _list(catalog: Catalog) -> None:
    if catalog.notice:
        print(catalog.notice)
    for restaurant in catalog.restaurants:
        print(f"\n{restaurant.id}: {restaurant.name}")
        for tier in restaurant.tiers:
            price = show.exact_money(tier.payable_price)
            print(f"  vé {tier.id}: {price} phải trả, {len(tier.dish_ids)} món")
        print("  món: " + ", ".join(f"{d.id} ({d.name})" for d in restaurant.dishes))
    print("\nNgười ăn mẫu")
    for diner in catalog.sample_diners:
        print(f"  {diner.id}: {diner.name}, {diner.capacity_g} g")


def _evaluate_csv(args: argparse.Namespace, catalog: Catalog) -> None:
    with args.file.open("rb") as file:
        menu = MenuEditor.preview_csv(file.read(MAX_BYTES + 1))
    for error in menu.errors:
        where = f", cột {error.column}" if error.column else ""
        print(f"Bỏ qua dòng {error.line}{where}: {error.message}", file=sys.stderr)
    for dish in menu.duplicates:
        print(f"Bỏ qua món trùng tên: {dish.name}", file=sys.stderr)
    tier = TicketTier(
        id="csv",
        name=args.file.stem,
        list_price=args.price,
        dish_ids=tuple(dish.id for dish in menu.dishes),
        surcharge_percent=args.surcharge,
        tax_percent=args.tax,
    )
    restaurant = Restaurant("csv", "Thực đơn của bạn", menu.dishes, (tier,))
    restaurants = InMemoryRestaurants([restaurant])
    restaurant = _record_answers(args, restaurants, restaurant)
    advisor = TicketAdvisor(restaurants)
    advice = advisor.advise(_request(args, catalog, restaurant, "csv"))
    _print(args, show.advice_json(advice), show.advice_text(advice, explain=args.explain))


def run(args: argparse.Namespace) -> None:
    if args.command == "serve":
        _serve()
        return
    catalog = load_catalog(args.catalog) if args.catalog else load_demo_catalog()
    if args.command == "list":
        _list(catalog)
        return
    if args.command == "evaluate-csv":
        _evaluate_csv(args, catalog)
        return

    restaurants = InMemoryRestaurants(catalog.restaurants)
    advisor = TicketAdvisor(restaurants)
    restaurant = _record_answers(args, restaurants, restaurants.get(args.restaurant))
    request = _request(args, catalog, restaurant, args.tier)
    if args.command == "evaluate":
        advice = advisor.advise(request)
        _print(args, show.advice_json(advice), show.advice_text(advice, explain=args.explain))
    elif args.command == "compare":
        comparison, reference = advisor.compare_with_reference(request, args.with_tier)
        names = restaurant.tier(args.tier).name, restaurant.tier(args.with_tier).name
        _print(
            args,
            show.comparison_json(comparison, restaurant, reference),
            show.comparison_text(comparison, restaurant, *names, reference),
        )
    else:
        changes = Changes(
            capacity_g=args.to_capacity,
            payable_price=args.to_price,
            style=EatingStyle(args.to_style) if args.to_style else None,
            max_portions=args.to_max_portions,
            precooked=args.to_precooked,
            stars=_stars(restaurant, args.to_rate),
        )
        result, what_if_reference = advisor.what_if_with_reference(request, changes)
        _print(
            args,
            show.what_if_json(result, restaurant, what_if_reference),
            show.what_if_text(result, restaurant, what_if_reference),
        )


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logging.basicConfig(level=logging.INFO if args.verbose else logging.WARNING)
    try:
        run(args)
    except SmartBuffetError as error:
        print(f"Lỗi: {error}", file=sys.stderr)
        return 2
    except OSError as error:
        print(f"Lỗi: không đọc được file ({error.strerror})", file=sys.stderr)
        return 2
    return 0
