"""Serves the built web interface from the same origin as the API.

Two fixed addresses and no catch-all, so an unknown address still gets the API's own 404. The
interface keeps its screens behind `#`, which a browser never sends: nothing to route here.
"""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from starlette.responses import FileResponse, HTMLResponse, Response
from starlette.staticfiles import StaticFiles
from starlette.types import Scope

BUILD = Path(__file__).resolve().parent.parent / "web"  # written by `npm run build` in frontend/

# Everything comes from this server. Inline styles only: the dialog component locks scrolling
# with a style element, and a style cannot send data anywhere under this policy.
PAGE_POLICY = (
    "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data:; font-src 'self'; connect-src 'self'; "
    "base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
)
NOT_BUILT = """<!doctype html><html lang="vi"><meta charset="utf-8">
<title>Smart Buffet Optimizer</title>
<p>Giao diện chưa được build. API vẫn chạy: <a href="/docs">/docs</a>.
Cách build: xem README của dự án.</p></html>"""


class _Assets(StaticFiles):
    """File names carry a hash of the content, so a browser may keep them for good."""

    async def check_config(self) -> None:
        """Before the first build there is no folder: that is a 404, not a server error."""

    async def get_response(self, path: str, scope: Scope) -> Response:
        response = await super().get_response(path, scope)
        response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
        return response


def install(app: FastAPI, build: Path = BUILD) -> None:
    @app.get("/", include_in_schema=False)
    def website() -> Response:
        page = build / "index.html"
        response = FileResponse(page) if page.is_file() else HTMLResponse(NOT_BUILT, 503)
        response.headers["Content-Security-Policy"] = PAGE_POLICY
        return response

    # Checked per request, so building while the server runs is enough.
    app.mount("/assets", _Assets(directory=build / "assets", check_dir=False), name="assets")
