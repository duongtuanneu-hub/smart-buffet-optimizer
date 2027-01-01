"""The first and last thing every request meets.

There is no login, so the only protection is where a request comes from: this computer, and not
a web page of somebody else. Plain ASGI, because it must act before a body is read.
"""

from __future__ import annotations

import ipaddress
import logging
import time
import traceback
from pathlib import Path

from starlette.datastructures import Headers, MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.core.http_errors import error_response

logger = logging.getLogger(__name__)

LOCAL_NAMES = frozenset({"127.0.0.1", "localhost"})
SAFE_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})
RESPONSE_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Cross-Origin-Resource-Policy": "same-origin",
}


class _BodyTooLarge(Exception):
    pass


def denial(scope: Scope, gateway_socket: Path | None = None) -> tuple[str, str] | None:
    """(code, message) when the request must not be served."""
    if not _came_the_expected_way(scope, gateway_socket):
        return "not_local", "only this computer may use the API"
    headers = Headers(scope=scope)
    if "forwarded" in headers or "x-forwarded-for" in headers:
        # A proxy on this computer makes everybody behind it look local.
        return "not_local", "the API does not work behind a proxy"
    host = headers.get("host", "")
    # A foreign name that resolves to 127.0.0.1 would let its web page read everything.
    if host.rpartition(":")[0] not in LOCAL_NAMES and host not in LOCAL_NAMES:
        return "invalid_host", "the Host header must be localhost or 127.0.0.1"
    if scope["method"] in SAFE_METHODS:
        return None
    # Browsers add these headers themselves; a page cannot remove or fake them.
    origin = headers.get("origin")
    site = headers.get("sec-fetch-site", "none")
    if (origin is not None and origin != f"{scope['scheme']}://{host}") or site not in (
        "same-origin",
        "none",
    ):
        return "cross_site_request", "requests from other web sites are not accepted"
    return None


def _came_the_expected_way(scope: Scope, gateway_socket: Path | None) -> bool:
    client = scope.get("client")
    if gateway_socket is None:
        return client is not None and _is_loopback(client[0])
    # Without a client alone proves nothing: the server must also name the very socket that
    # only this user can reach. A port, even on this computer, would be a way around the gateway.
    server = scope.get("server")
    return client is None and server is not None and tuple(server) == (str(gateway_socket), None)


def _is_loopback(address: str) -> bool:
    try:
        return ipaddress.ip_address(address).is_loopback
    except ValueError:
        return False


class RequestGuard:
    def __init__(
        self, app: ASGIApp, max_body_bytes: int, gateway_socket: Path | None = None
    ) -> None:
        self._app = app
        self._max_body_bytes = max_body_bytes
        self._gateway_socket = gateway_socket

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "lifespan":
            await self._app(scope, receive, send)
            return
        if scope["type"] != "http":
            return  # there are no WebSockets

        started = time.perf_counter()
        received = 0
        too_large = False
        status = 0

        async def limited_receive() -> Message:
            nonlocal received, too_large
            message = await receive()
            received += len(message.get("body", b""))
            if received > self._max_body_bytes:
                too_large = True
                raise _BodyTooLarge
            return message

        async def finish(message: Message) -> None:
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
                headers = MutableHeaders(scope=message)
                for name, value in RESPONSE_HEADERS.items():
                    headers[name] = value
                # Results tell something about a diner. Only the website's own files say otherwise.
                headers.setdefault("Cache-Control", "no-store")
            await send(message)

        async def unless_too_large(message: Message) -> None:
            # FastAPI turns a failed read into a 400, which would hide the real reason.
            if not too_large:
                await finish(message)

        refused = denial(scope, self._gateway_socket)
        if refused is not None:
            await error_response(403, *refused)(scope, receive, finish)
        elif _declared_length(scope) > self._max_body_bytes:
            too_large = True
        else:
            try:
                await self._app(scope, limited_receive, unless_too_large)
            except _BodyTooLarge:
                pass
            except Exception as error:
                # The text of an exception can repeat what a diner sent. Its place cannot.
                place = "".join(traceback.format_list(traceback.extract_tb(error.__traceback__)))
                logger.error("unexpected %s\n%s", type(error).__name__, place)
                if status:
                    raise RuntimeError("the response broke off") from None
                await error_response(500, "internal_error", "something went wrong")(
                    scope, receive, finish
                )
        if too_large and not status:
            await error_response(413, "payload_too_large", "the request is too large")(
                scope, receive, finish
            )
        # The template of the route, never the address as typed: people may put anything there.
        route = getattr(scope.get("route"), "path", "(no route)")
        milliseconds = (time.perf_counter() - started) * 1000
        logger.info("%s %s %d in %.0f ms", scope["method"], route, status, milliseconds)


def _declared_length(scope: Scope) -> int:
    text = Headers(scope=scope).get("content-length", "")
    return int(text) if text.isascii() and text.isdigit() and len(text) < 19 else 0
