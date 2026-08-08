"""Liveness and readiness endpoints.

Honest and connectivity-only for M0.1 (per approved plan): readiness verifies
PostgreSQL (``SELECT 1``) and Redis (``PING``) reachability. It requires no schema,
migrations, authentication, or tenant context.
"""

from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.core.config import get_settings
from app.store.engine import check_database
from app.store.redis import check_redis

router = APIRouter(prefix="/health", tags=["health"])


class LiveResponse(BaseModel):
    status: str


class ReadyResponse(BaseModel):
    status: str
    checks: dict[str, bool]


@router.get("/live", response_model=LiveResponse)
async def live() -> LiveResponse:
    """Liveness: the process is up. No dependency checks."""
    return LiveResponse(status="ok")


@router.get(
    "/ready",
    responses={200: {"model": ReadyResponse}, 503: {"model": ReadyResponse}},
)
async def ready() -> JSONResponse:
    """Readiness: verify PostgreSQL and Redis connectivity. 200 if both pass, else 503."""
    timeout = get_settings().readiness_timeout_seconds
    checks = {
        "database": await check_database(timeout),
        "redis": await check_redis(timeout),
    }
    ok = all(checks.values())
    payload = ReadyResponse(status="ready" if ok else "not_ready", checks=checks)
    return JSONResponse(status_code=200 if ok else 503, content=payload.model_dump())
