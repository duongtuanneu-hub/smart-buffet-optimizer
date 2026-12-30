"""What the endpoints receive from the application."""

from __future__ import annotations

from smart_buffet.application.advisor import TicketAdvisor
from smart_buffet.modules.menu.memory import InMemoryRestaurants
from smart_buffet.modules.menu.models import Restaurant
from smart_buffet.modules.menu.ports import RestaurantRepository


def advisor_for(
    restaurants: RestaurantRepository, restaurant_id: str
) -> tuple[Restaurant, TicketAdvisor]:
    """One read per request, so every number of an answer comes from the same menu."""
    restaurant = restaurants.get(restaurant_id)
    return restaurant, TicketAdvisor(InMemoryRestaurants([restaurant]))
