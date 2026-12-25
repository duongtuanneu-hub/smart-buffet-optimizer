"""Builds the web application: `uvicorn --factory smart_buffet.api.app:create_app`.

Normally started with `python -m smart_buffet serve`, which only listens on this computer.
"""

from __future__ import annotations

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI
from starlette.concurrency import run_in_threadpool

from smart_buffet import __version__
from smart_buffet.api import errors
from smart_buffet.api.dependencies import Restaurants
from smart_buffet.api.guard import RequestGuard
from smart_buffet.api.routes import calculations, previews, restaurants
from smart_buffet.api.schemas import ErrorOut, HealthOut
from smart_buffet.application.seeding import seed
from smart_buffet.infrastructure.csv_menu import MAX_BYTES
from smart_buffet.infrastructure.json_catalog import load_demo_catalog
from smart_buffet.infrastructure.sqlite import SqliteRestaurants
from smart_buffet.settings import Settings

logger = logging.getLogger(__name__)

# The largest upload, plus room for the multipart envelope around it.
MAX_BODY_BYTES = MAX_BYTES + 64 * 1024

DESCRIPTION = """
Vé buffet này có đáng với bạn không, trước khi mua?

- Chỉ dùng trên máy cá nhân: chưa có đăng nhập.
- Hồ sơ người ăn chỉ nằm trong thân request, không được lưu.
- Không kết quả nào khẳng định một món dùng được cho người dị ứng.
- Tham số của bộ tính và bộ giá mẫu là **tạm thời**, chưa được duyệt cho sản phẩm thật.
"""

health_router = APIRouter(tags=["Hệ thống"])


@health_router.get("/health", summary="Ứng dụng và database còn chạy không")
def health(restaurants: Restaurants) -> HealthOut:
    restaurants.summaries(limit=1)
    return HealthOut(status="ok", version=__version__)


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings.from_env()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app.state.restaurants = await run_in_threadpool(_open_store, settings)
        yield

    app = FastAPI(
        title="Smart Buffet Optimizer",
        version=__version__,
        description=DESCRIPTION,
        lifespan=lifespan,
        redoc_url=None,
        responses={422: {"model": ErrorOut}, 503: {"model": ErrorOut}},
    )
    errors.install(app)
    app.add_middleware(RequestGuard, max_body_bytes=MAX_BODY_BYTES)
    for router in (
        health_router,
        restaurants.router,
        previews.router,
        calculations.router,
    ):
        app.include_router(router, prefix="/api/v1")
    return app


def _open_store(settings: Settings) -> SqliteRestaurants:
    store = SqliteRestaurants.open(settings.database)
    if settings.seed_demo:
        logger.info("added %d sample restaurants", seed(store, load_demo_catalog().restaurants))
    return store
