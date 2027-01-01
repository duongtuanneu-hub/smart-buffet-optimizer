"""FastAPI injection for menu use cases."""

from __future__ import annotations

from typing import Annotated, cast

from fastapi import Depends, Path, Request

from app.modules.menu.ports import RestaurantRepository
from app.modules.menu.service import MenuEditor
from app.shared.schema import Id

RestaurantId = Annotated[Id, Path(examples=["mau"])]
DishId = Annotated[Id, Path(examples=["muc"])]


def get_restaurants(request: Request) -> RestaurantRepository:
    return cast(RestaurantRepository, request.app.state.restaurants)


Restaurants = Annotated[RestaurantRepository, Depends(get_restaurants)]


def get_editor(restaurants: Restaurants) -> MenuEditor:
    return MenuEditor(restaurants)


Editor = Annotated[MenuEditor, Depends(get_editor)]
