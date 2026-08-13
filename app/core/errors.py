"""Application error hierarchy and RFC-9457 ``application/problem+json`` handlers.

Errors are surfaced through a small typed hierarchy and rendered centrally so the
HTTP surface stays consistent (docs-v2/11-api-spec.md, docs-v2/16-coding-standards.md).
Internal details are never leaked to clients.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import ValidationError as PydanticValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

PROBLEM_CONTENT_TYPE = "application/problem+json"


class AppError(Exception):
    """Base application error mapped to an RFC-9457 problem response."""

    status_code: int = 500
    title: str = "Internal Server Error"
    type_: str = "about:blank"

    def __init__(self, detail: str | None = None) -> None:
        super().__init__(detail or self.title)
        self.detail = detail or self.title
        self.headers: dict[str, str] | None = None


class ServiceUnavailableError(AppError):
    """A required dependency is unavailable."""

    status_code = 503
    title = "Service Unavailable"


class UnauthorizedError(AppError):
    status_code = 401
    title = "Unauthorized"


class ForbiddenError(AppError):
    status_code = 403
    title = "Forbidden"


class NotFoundError(AppError):
    status_code = 404
    title = "Not Found"


class UnprocessableError(AppError):
    status_code = 422
    title = "Unprocessable Entity"


class ConflictError(AppError):
    status_code = 409
    title = "Conflict"


class PaymentRequiredError(AppError):
    """A quota / budget was exceeded ([11] 402)."""

    status_code = 402
    title = "Payment Required"


class InvalidTransitionError(ConflictError):
    """An illegal run state-machine transition was attempted (ADR-0014)."""


class RateLimitedError(AppError):
    status_code = 429
    title = "Too Many Requests"

    def __init__(self, detail: str | None = None, *, retry_after: int | None = None) -> None:
        super().__init__(detail)
        if retry_after is not None:
            self.headers = {"Retry-After": str(retry_after)}


def _problem(
    status: int,
    title: str,
    detail: str,
    type_: str = "about:blank",
    extra: dict[str, Any] | None = None,
) -> JSONResponse:
    body: dict[str, Any] = {"type": type_, "title": title, "status": status, "detail": detail}
    if extra:
        body.update(extra)
    return JSONResponse(status_code=status, content=body, media_type=PROBLEM_CONTENT_TYPE)


def register_exception_handlers(app: FastAPI) -> None:
    """Register the central problem+json exception handlers on ``app``."""

    @app.exception_handler(AppError)
    async def _handle_app_error(_: Request, exc: AppError) -> JSONResponse:
        response = _problem(exc.status_code, exc.title, exc.detail, exc.type_)
        for key, value in (exc.headers or {}).items():
            response.headers[key] = value
        return response

    def _sanitize_errors(errors: Sequence[Any]) -> list[dict[str, Any]]:
        return [
            {"loc": list(e.get("loc", ())), "msg": e.get("msg", ""), "type": e.get("type", "")}
            for e in errors
        ]

    @app.exception_handler(RequestValidationError)
    async def _handle_validation(_: Request, exc: RequestValidationError) -> JSONResponse:
        return _problem(
            422,
            "Unprocessable Entity",
            "Request validation failed.",
            extra={"errors": _sanitize_errors(exc.errors())},
        )

    @app.exception_handler(PydanticValidationError)
    async def _handle_pydantic(_: Request, exc: PydanticValidationError) -> JSONResponse:
        # Raised by domain intake validation (e.g. invalid property inputs).
        return _problem(
            422,
            "Unprocessable Entity",
            "Input validation failed.",
            extra={"errors": _sanitize_errors(exc.errors())},
        )

    @app.exception_handler(StarletteHTTPException)
    async def _handle_http(_: Request, exc: StarletteHTTPException) -> JSONResponse:
        return _problem(exc.status_code, "HTTP Error", str(exc.detail))

    @app.exception_handler(Exception)
    async def _handle_unhandled(_: Request, exc: Exception) -> JSONResponse:
        # Never leak internals to the client; the traceback is logged upstream.
        return _problem(500, "Internal Server Error", "An unexpected error occurred.")
