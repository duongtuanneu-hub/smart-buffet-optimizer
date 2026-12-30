"""FastAPI injection for menu use cases."""

from __future__ import annotations

from typing import Annotated, cast

from fastapi import Depends, Request

from smart_buffet.modules.menu.ports import RestaurantRepository
from smart_buffet.modules.menu.service import MenuEditor


def get_restaurants(request: Request) -> RestaurantRepository:
    return cast(RestaurantRepository, request.app.state.restaurants)


Restaurants = Annotated[RestaurantRepository, Depends(get_restaurants)]


def get_editor(restaurants: Restaurants) -> MenuEditor:
    return MenuEditor(restaurants)


Editor = Annotated[MenuEditor, Depends(get_editor)]
