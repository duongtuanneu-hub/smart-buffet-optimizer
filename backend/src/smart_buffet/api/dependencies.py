"""What the endpoints receive from the application."""

from __future__ import annotations

from typing import Annotated, cast

from fastapi import Depends, Request

from smart_buffet.application.advisor import TicketAdvisor
from smart_buffet.application.menu_editor import MenuEditor
from smart_buffet.application.ports import RestaurantRepository
from smart_buffet.domain.models import Restaurant
from smart_buffet.infrastructure.memory import InMemoryRestaurants


def get_restaurants(request: Request) -> RestaurantRepository:
    return cast(RestaurantRepository, request.app.state.restaurants)


Restaurants = Annotated[RestaurantRepository, Depends(get_restaurants)]


def get_editor(restaurants: Restaurants) -> MenuEditor:
    return MenuEditor(restaurants)


Editor = Annotated[MenuEditor, Depends(get_editor)]


def advisor_for(
    restaurants: RestaurantRepository, restaurant_id: str
) -> tuple[Restaurant, TicketAdvisor]:
    """One read per request, so every number of an answer comes from the same menu."""
    restaurant = restaurants.get(restaurant_id)
    return restaurant, TicketAdvisor(InMemoryRestaurants([restaurant]))
