"""Every error leaves in one shape and never repeats what was sent: it may be about health."""

from __future__ import annotations

import logging
from collections.abc import Mapping, Sequence
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException
from starlette.responses import JSONResponse, Response

from smart_buffet.modules.menu.service import DuplicateDishesError
from smart_buffet.shared.errors import (
    ConflictError,
    NotFoundError,
    SmartBuffetError,
    StorageBusyError,
    StorageError,
    ValidationError,
)
from smart_buffet.shared.schema import field_names

logger = logging.getLogger(__name__)

HTTP_ERRORS = {
    400: ("bad_request", "the request cannot be read"),
    404: ("not_found", "there is no such address"),
    405: ("method_not_allowed", "this address does not support the method"),
    413: ("payload_too_large", "the request is too large"),
    415: ("unsupported_media_type", "the file must be a CSV file"),
}


def error_response(
    status: int,
    code: str,
    message: str,
    field: str | None = None,
    *,
    conflicts: list[dict[str, Any]] | None = None,
    headers: Mapping[str, str] | None = None,
) -> JSONResponse:
    error: dict[str, Any] = {"code": code, "field": field, "message": message}
    if conflicts is not None:
        error["conflicts"] = conflicts
    return JSONResponse({"error": error}, status, headers)


def install(app: FastAPI) -> None:
    app.add_exception_handler(SmartBuffetError, _expected)
    app.add_exception_handler(RequestValidationError, _invalid_request)
    app.add_exception_handler(HTTPException, _http)


def _expected(request: Request, error: Exception) -> Response:
    if isinstance(error, ValidationError):
        # The models say `tier.dish_ids`; in the request that field is just `dish_ids`.
        field = error.field
        for model in ("restaurant.", "tier.", "dish."):
            field = field.removeprefix(model)
        return error_response(422, "validation_error", error.message, field)
    if isinstance(error, NotFoundError):
        return error_response(404, "not_found", str(error))
    if isinstance(error, DuplicateDishesError):
        conflicts = [
            {
                "index": conflict.index,
                "existing_dish_id": conflict.existing_id,
                "existing_name": conflict.existing_name,
                "would_change": list(conflict.would_change),
                "answers_to_ask_again": list(conflict.answers_to_ask_again),
            }
            for conflict in error.conflicts
        ]
        return error_response(409, "duplicate_dishes", str(error), "dishes", conflicts=conflicts)
    if isinstance(error, ConflictError):
        return error_response(409, "conflict", str(error))
    # Repository diagnostics can contain input values. Never return or log their text.
    if isinstance(error, StorageBusyError):
        return error_response(
            503, "storage_busy", "the database is busy, try again", headers={"Retry-After": "1"}
        )
    assert isinstance(error, StorageError)
    logger.error("storage failed: %s", type(error.__cause__).__name__)
    return error_response(503, "storage_unavailable", "the database cannot be read or written")


def _http(request: Request, error: Exception) -> Response:
    assert isinstance(error, HTTPException)
    code, message = HTTP_ERRORS.get(error.status_code, ("http_error", "the request failed"))
    return error_response(error.status_code, code, message, headers=error.headers)


def _invalid_request(request: Request, error: Exception) -> Response:
    """Reports the first problem."""
    assert isinstance(error, RequestValidationError)
    first = error.errors()[0]
    # Unreadable JSON has a position in the text, not a field.
    # Extra keys are chosen by the sender, even if their name is valid in another model.
    location = first["loc"][:-1] if first["type"] == "extra_forbidden" else first["loc"]
    field = None if first["type"] == "json_invalid" else _field(location)
    return error_response(422, "validation_error", _reason(first), field)


def _field(location: Sequence[str | int]) -> str | None:
    """`dishes[3].name`. Stops at the first name we did not define: a sender chose that one."""
    path = ""
    for part in location[1:]:
        if isinstance(part, int):
            path += f"[{part}]"
        elif part in field_names():
            path += f".{part}" if path else part
            # Even a key named like a schema field is a user-supplied dish identifier.
            if part == "stars":
                break
        else:
            break
    return path or None


def _reason(problem: Mapping[str, Any]) -> str:
    limits: Mapping[str, Any] = problem.get("ctx") or {}
    match problem["type"]:
        case "missing":
            return "is required"
        case "extra_forbidden":
            return "has an unknown field"
        case "json_invalid":
            return "must be valid JSON"
        case "greater_than_equal":
            return f"must be at least {limits['ge']}"
        case "greater_than":
            return f"must be greater than {limits['gt']}"
        case "less_than_equal":
            return f"must be at most {limits['le']}"
        case "enum" | "literal_error":
            return f"must be one of {limits['expected']}"
        case "too_short" | "string_too_short":
            return f"must have at least {limits['min_length']} items or characters"
        case "too_long" | "string_too_long":
            return f"must have at most {limits['max_length']} items or characters"
        case "string_pattern_mismatch":
            return "has characters that are not allowed"
        case "value_error":
            return str(limits["error"])  # written in schemas.py, without the value
        case kind if kind.endswith(("_type", "_parsing")):
            return "has the wrong type"
    return "is not valid"
