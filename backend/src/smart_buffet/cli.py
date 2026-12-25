"""Command line front end, the first way to use the product from end to end."""

from __future__ import annotations

import argparse
import json
import logging
import sys
from collections.abc import Sequence
from pathlib import Path

from smart_buffet import presentation as show
from smart_buffet.application.advisor import Changes, TicketAdvisor, TicketRequest
from smart_buffet.domain.errors import SmartBuffetError, ValidationError
from smart_buffet.domain.models import (
    AllergenGroup,
    DinerProfile,
    Restaurant,
    TicketTier,
    name_key,
)
from smart_buffet.engine.evaluation import MealAssumptions
from smart_buffet.engine.policy import DEFAULT_POLICY, EatingStyle
from smart_buffet.infrastructure.csv_menu import MAX_BYTES, parse_csv_menu
from smart_buffet.infrastructure.json_catalog import Catalog, load_catalog, load_demo_catalog
from smart_buffet.infrastructure.memory import InMemoryRestaurants

DEFAULT_CAPACITY_G = 450
LIKED_STARS = 5
STYLES = [style.value for style in EatingStyle]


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
    diner.add_argument("--style", choices=STYLES)
    diner.add_argument("--max-portions", type=int, help="số phần tối đa mỗi món")
    diner.add_argument("--precooked", action="store_true", help="hải sản là hàng hấp sẵn")
    diner.add_argument("--json", action="store_true")

    ticket = argparse.ArgumentParser(add_help=False)
    ticket.add_argument("--restaurant", default="mau")
    ticket.add_argument("--tier", default="premium")

    evaluate = commands.add_parser("evaluate", parents=[ticket, diner], help="đánh giá một vé")
    evaluate.add_argument("--explain", action="store_true", help="vì sao món khác không được chọn")

    compare = commands.add_parser("compare", parents=[ticket, diner], help="so hai hạng vé")
    compare.add_argument("--with-tier", default="standard")

    what_if = commands.add_parser("what-if", parents=[ticket, diner], help="thử thay đổi")
    what_if.add_argument("--to-capacity", type=int, metavar="GRAM")
    what_if.add_argument("--to-price", type=int, metavar="ĐỒNG", help="giá phải trả")
    what_if.add_argument("--to-style", choices=STYLES)
    what_if.add_argument("--to-max-portions", type=int)
    what_if.add_argument("--to-precooked", action=argparse.BooleanOptionalAction)

    own = commands.add_parser("evaluate-csv", parents=[diner], help="đánh giá thực đơn của bạn")
    own.add_argument("--file", type=Path, required=True)
    own.add_argument("--price", type=int, required=True, metavar="ĐỒNG", help="giá niêm yết")
    own.add_argument("--tax", type=float, default=0, metavar="%%")
    own.add_argument("--surcharge", type=float, default=0, metavar="%%")
    own.add_argument("--explain", action="store_true")
    return parser


def _dish_ids(restaurant: Restaurant, mentioned: Sequence[str]) -> list[str]:
    """People type names; ids work too. An unknown one passes through and is rejected later."""
    ids = {dish.id for dish in restaurant.dishes}
    by_name = {name_key(dish.name): dish.id for dish in restaurant.dishes}
    return [text if text in ids else by_name.get(name_key(text), text) for text in mentioned]


def _warn_about_unused_options(args: argparse.Namespace, restaurant: Restaurant) -> None:
    styles = {args.style, getattr(args, "to_style", None)} - {None} or {
        DEFAULT_POLICY.default_style
    }
    if args.like and not any(DEFAULT_POLICY.styles[s].preference_strength for s in styles):
        print(
            "Lưu ý: --like chỉ tác động tới cách ăn theo sở thích (--style personalized).",
            file=sys.stderr,
        )
    if args.precooked and not any(dish.precooked_price for dish in restaurant.dishes):
        print(
            "Lưu ý: thực đơn này không có giá hàng hấp sẵn nên --precooked không có tác dụng.",
            file=sys.stderr,
        )


def _profile(
    args: argparse.Namespace, catalog: Catalog, restaurant: Restaurant
) -> DinerProfile:
    capacity, allergens = DEFAULT_CAPACITY_G, set(args.allergen)
    if args.diner:
        sample = next((d.profile for d in catalog.sample_diners if d.id == args.diner), None)
        if sample is None:
            raise ValidationError("diner", "is not in the catalogue")
        capacity = sample.capacity_g
        allergens |= sample.allergens  # declaring more never drops one
    return DinerProfile(
        capacity_g=capacity if args.capacity is None else args.capacity,
        allergens=frozenset(allergens),
        avoided_dish_ids=frozenset(_dish_ids(restaurant, args.avoid)),
        stars=dict.fromkeys(_dish_ids(restaurant, args.like), LIKED_STARS),
    )


def _request(
    args: argparse.Namespace, catalog: Catalog, restaurant: Restaurant, tier: str
) -> TicketRequest:
    _warn_about_unused_options(args, restaurant)
    return TicketRequest(
        restaurant_id=restaurant.id,
        tier_id=tier,
        profile=_profile(args, catalog, restaurant),
        style=EatingStyle(args.style) if args.style else None,
        assumptions=MealAssumptions(args.precooked, args.max_portions),
    )


def _print(args: argparse.Namespace, data: dict, text: str) -> None:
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
        print(f"  {diner.id}: {diner.name}, {diner.profile.capacity_g} g")


def _evaluate_csv(args: argparse.Namespace, catalog: Catalog) -> None:
    with args.file.open("rb") as file:
        menu = parse_csv_menu(file.read(MAX_BYTES + 1))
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
    advisor = TicketAdvisor(InMemoryRestaurants([restaurant]))
    advice = advisor.advise(_request(args, catalog, restaurant, "csv"))
    _print(args, show.advice_json(advice), show.advice_text(advice, explain=args.explain))


def run(args: argparse.Namespace) -> None:
    catalog = load_catalog(args.catalog) if args.catalog else load_demo_catalog()
    if args.command == "list":
        _list(catalog)
        return
    if args.command == "evaluate-csv":
        _evaluate_csv(args, catalog)
        return

    restaurants = InMemoryRestaurants(catalog.restaurants)
    advisor = TicketAdvisor(restaurants)
    restaurant = restaurants.get(args.restaurant)
    request = _request(args, catalog, restaurant, args.tier)
    if args.command == "evaluate":
        advice = advisor.advise(request)
        _print(args, show.advice_json(advice), show.advice_text(advice, explain=args.explain))
    elif args.command == "compare":
        comparison = advisor.compare(request, args.with_tier)
        names = restaurant.tier(args.tier).name, restaurant.tier(args.with_tier).name
        _print(
            args,
            show.comparison_json(comparison, restaurant),
            show.comparison_text(comparison, restaurant, *names),
        )
    else:
        changes = Changes(
            capacity_g=args.to_capacity,
            payable_price=args.to_price,
            style=EatingStyle(args.to_style) if args.to_style else None,
            max_portions=args.to_max_portions,
            precooked=args.to_precooked,
        )
        result = advisor.what_if(request, changes)
        _print(args, show.what_if_json(result, restaurant), show.what_if_text(result, restaurant))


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
