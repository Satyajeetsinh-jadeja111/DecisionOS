"""FastAPI application factory — the ``api`` runtime entrypoint (``app.main:app``).

Wires logging, request-id correlation, central problem+json error handling, the v1
router, and graceful shutdown of pooled connections (ADR-0001, ADR-0002).
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from app.api.router import api_router
from app.core.config import get_settings
from app.core.errors import register_exception_handlers
from app.core.logging import configure_logging
from app.core.middleware import request_id_middleware, security_headers_middleware
from app.store.engine import get_engine
from app.store.redis import get_redis

_STATIC_DIR = Path(__file__).resolve().parent / "static"


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Manage startup/shutdown. On shutdown, dispose pooled DB/Redis connections."""
    yield
    await get_engine().dispose()
    await get_redis().aclose()


def create_app() -> FastAPI:
    """Build and configure the FastAPI application."""
    settings = get_settings()
    configure_logging(level=settings.log_level, json_output=settings.log_json)

    # Self-host the Swagger UI assets (no CDN) so /docs works offline / behind a
    # proxy — the default docs load JS/CSS from cdn.jsdelivr.net, which renders a
    # blank page wherever that CDN is unreachable. Disable the default /docs and
    # serve a custom one backed by app/static/docs/*.
    app = FastAPI(
        title="DecisionOS API",
        version=settings.version,
        lifespan=lifespan,
        docs_url=None,
        redoc_url=None,
    )
    app.mount("/static", StaticFiles(directory=str(_STATIC_DIR)), name="static")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_allow_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.middleware("http")(security_headers_middleware)
    app.middleware("http")(request_id_middleware)
    register_exception_handlers(app)
    app.include_router(api_router, prefix=settings.api_v1_prefix)

    @app.get("/docs", include_in_schema=False)
    async def swagger_ui() -> HTMLResponse:
        response = get_swagger_ui_html(
            openapi_url=app.openapi_url or "/openapi.json",
            title="DecisionOS API — docs",
            swagger_js_url="/static/docs/swagger-ui-bundle.js",
            swagger_css_url="/static/docs/swagger-ui.css",
        )
        # The app-wide CSP is `default-src 'none'` (correct for JSON API responses),
        # which would block Swagger UI's own script/style. Relax it for this one HTML
        # page — still same-origin only, plus the inline init script Swagger emits.
        # (The security middleware uses setdefault, so this is not overridden.)
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self' 'unsafe-inline'; "
            "style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
            "connect-src 'self'; worker-src 'self' blob:; frame-ancestors 'none'"
        )
        return response

    @app.get("/")
    async def root() -> dict[str, str]:
        return {
            "service": settings.service_name,
            "version": settings.version,
            "status": "ok",
        }

    return app


app = create_app()
