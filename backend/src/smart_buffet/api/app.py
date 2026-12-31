"""Builds the web application.

Start it with `python -m smart_buffet serve` only: that listens on this computer alone and keeps
addresses out of the log. Other ways of starting it do not promise that.
"""

from __future__ import annotations

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI
from fastapi.openapi.docs import get_swagger_ui_html
from starlette.concurrency import run_in_threadpool
from starlette.responses import HTMLResponse

from smart_buffet import __version__
from smart_buffet.api import errors, website
from smart_buffet.api.guard import RequestGuard
from smart_buffet.modules.menu import router as menu
from smart_buffet.modules.menu.dependencies import Editor
from smart_buffet.modules.menu.json_catalog import load_demo_catalog
from smart_buffet.modules.menu.limits import MAX_BYTES
from smart_buffet.modules.menu.repository import SqliteRestaurants
from smart_buffet.modules.menu.seeding import seed
from smart_buffet.modules.optimizer import router as optimizer
from smart_buffet.modules.profile_qa import router as profile_qa
from smart_buffet.settings import Settings
from smart_buffet.shared.schema import ErrorOut, HealthOut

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

# The page at /docs shares its origin with the API, so it could read whatever is typed there. One
# exact version, checked by the browser against its hash, and no connection to anywhere but this
# server. A new version needs new hashes: https://data.jsdelivr.com/v1/packages/npm/swagger-ui-dist@…
SWAGGER = "https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.17.14/swagger-ui"
SWAGGER_HASHES = {
    f"{SWAGGER}-bundle.js": "sha256-wuSp7wgUSDn/R8FCAgY+z+TlnnCk5xVKJr1Q2IDIi6E=",
    f"{SWAGGER}.css": "sha256-QBcPDuhZ0X+SExunBzKaiKBw5PZodNETZemnfSMvYRc=",
}
DOCS_POLICY = (
    f"default-src 'none'; script-src 'unsafe-inline' {SWAGGER}-bundle.js; "
    f"style-src 'unsafe-inline' {SWAGGER}.css; img-src data:; connect-src 'self'; "
    "base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
)

health_router = APIRouter(tags=["Hệ thống"])


@health_router.get("/health", summary="Ứng dụng và database còn chạy không")
def health(editor: Editor) -> HealthOut:
    editor.list_restaurants(limit=1)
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
        docs_url=None,  # replaced below
        redoc_url=None,
        responses={status: {"model": ErrorOut} for status in (400, 403, 413, 422, 500, 503)},
    )

    @app.get("/docs", include_in_schema=False)
    def documentation() -> HTMLResponse:
        page = get_swagger_ui_html(
            openapi_url="/openapi.json",
            title=app.title,
            swagger_js_url=f"{SWAGGER}-bundle.js",
            swagger_css_url=f"{SWAGGER}.css",
            swagger_favicon_url="data:,",
        )
        html = bytes(page.body).decode()
        for address, digest in SWAGGER_HASHES.items():
            html = html.replace(
                f'"{address}"', f'"{address}" integrity="{digest}" crossorigin="anonymous"'
            )
        return HTMLResponse(html, headers={"Content-Security-Policy": DOCS_POLICY})

    errors.install(app)
    app.add_middleware(RequestGuard, max_body_bytes=MAX_BODY_BYTES)
    for router in (
        health_router,
        menu.router,
        profile_qa.router,
        menu.previews_router,
        optimizer.router,
    ):
        app.include_router(router, prefix="/api/v1")
    website.install(app)
    return app


def _open_store(settings: Settings) -> SqliteRestaurants:
    store = SqliteRestaurants.open(settings.database)
    if settings.seed_demo:
        logger.info("added %d sample restaurants", seed(store, load_demo_catalog().restaurants))
    return store
