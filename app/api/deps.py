"""FastAPI dependencies: auth principal, RBAC, rate limiting, CSRF.

Tenant identity (org/role) comes only from the verified JWT — never from a client
header (O-5). Services then open the tenant session from these trusted values.
"""

from __future__ import annotations

import ipaddress
import uuid
from dataclasses import dataclass

import jwt
from fastapi import Depends, Request

from app.core.config import get_settings
from app.core.errors import ForbiddenError, RateLimitedError, UnauthorizedError
from app.core.ratelimit import check_rate_limit
from app.core.security import csrf_tokens_match, decode_access_token
from app.services.rbac import can_manage_org, can_write


@dataclass(frozen=True)
class Principal:
    user_id: uuid.UUID
    org_id: uuid.UUID
    role: str


def _bearer_token(request: Request) -> str | None:
    header = request.headers.get("Authorization")
    if header and header.lower().startswith("bearer "):
        return header[7:]
    return None


def _client_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


def client_ip(request: Request) -> str | None:
    """Return the client IP only if it is a valid address (for INET columns)."""
    host = request.client.host if request.client else None
    if host is None:
        return None
    try:
        ipaddress.ip_address(host)
    except ValueError:
        return None
    return host


async def get_principal(request: Request) -> Principal:
    token = _bearer_token(request)
    if not token:
        raise UnauthorizedError("missing bearer token")
    try:
        claims = decode_access_token(token)
    except jwt.PyJWTError as exc:
        raise UnauthorizedError("invalid or expired token") from exc
    return Principal(
        user_id=uuid.UUID(str(claims["sub"])),
        org_id=uuid.UUID(str(claims["org"])),
        role=str(claims["role"]),
    )


def require_write(principal: Principal = Depends(get_principal)) -> Principal:
    if not can_write(principal.role):
        raise ForbiddenError("insufficient role")
    return principal


def require_manage(principal: Principal = Depends(get_principal)) -> Principal:
    if not can_manage_org(principal.role):
        raise ForbiddenError("owner role required")
    return principal


async def rate_limit_auth(request: Request) -> None:
    settings = get_settings()
    if not settings.rate_limit_enabled:
        return
    allowed, retry_after = await check_rate_limit(
        f"auth:{_client_ip(request)}", settings.rate_limit_auth_per_minute
    )
    if not allowed:
        raise RateLimitedError("too many requests", retry_after=retry_after)


async def rate_limit_api(
    request: Request, principal: Principal = Depends(get_principal)
) -> Principal:
    settings = get_settings()
    if settings.rate_limit_enabled:
        allowed, retry_after = await check_rate_limit(
            f"api:{principal.org_id}:{principal.user_id}", settings.rate_limit_api_per_minute
        )
        if not allowed:
            raise RateLimitedError("too many requests", retry_after=retry_after)
    return principal


def csrf_protect(request: Request) -> None:
    """Double-submit CSRF check for cookie-authenticated state-changing requests."""
    settings = get_settings()
    cookie = request.cookies.get(settings.csrf_cookie_name)
    header = request.headers.get("X-CSRF-Token")
    if not csrf_tokens_match(cookie, header):
        raise ForbiddenError("CSRF token missing or invalid")


def get_refresh_cookie(request: Request) -> str | None:
    return request.cookies.get(get_settings().refresh_cookie_name)
