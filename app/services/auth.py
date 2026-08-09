"""Authentication service: signup, login, refresh (rotation + reuse detection), logout.

All tenant context is derived from trusted inputs (a verified user/session), never
from a client header. Refresh tokens are single-use: rotation revokes the old
session; presenting a revoked (already-rotated) token revokes the entire family.
"""

from __future__ import annotations

import datetime as dt
import uuid
from dataclasses import dataclass

from uuid6 import uuid7

from app.core.config import get_settings
from app.core.errors import ConflictError, ForbiddenError, UnauthorizedError
from app.core.roles import Role
from app.core.security import (
    create_access_token,
    generate_refresh_token,
    hash_password,
    hash_token,
    now_utc,
    verify_password,
)
from app.models import Membership
from app.store.repositories import audit, orgs, users
from app.store.session import tenant_session


@dataclass
class IssuedTokens:
    access_token: str
    expires_in: int
    refresh_token: str  # raw; the router sets it as an HttpOnly cookie
    refresh_expires_at: dt.datetime


def _pick_default_membership(memberships: list[Membership]) -> Membership:
    for m in memberships:
        if m.role == Role.OWNER.value:
            return m
    return memberships[0]


async def _issue_tokens(
    session: object,  # AsyncSession; typed loosely to avoid importing sqlalchemy here
    *,
    user_id: uuid.UUID,
    org_id: uuid.UUID,
    role: str,
    rotated_from: uuid.UUID | None = None,
    ip: str | None = None,
    user_agent: str | None = None,
) -> IssuedTokens:
    settings = get_settings()
    access = create_access_token(user_id=user_id, org_id=org_id, role=role)
    raw, token_hash = generate_refresh_token()
    expires_at = now_utc() + dt.timedelta(seconds=settings.refresh_token_ttl_seconds)
    await users.create_session(
        session,  # type: ignore[arg-type]
        user_id=user_id,
        refresh_token_hash=token_hash,
        expires_at=expires_at,
        ip=ip,
        user_agent=user_agent,
        rotated_from=rotated_from,
    )
    return IssuedTokens(
        access_token=access,
        expires_in=settings.access_token_ttl_seconds,
        refresh_token=raw,
        refresh_expires_at=expires_at,
    )


async def signup(
    *, email: str, password: str, name: str, org_name: str | None = None, ip: str | None = None
) -> IssuedTokens:
    email = email.lower()
    async with tenant_session() as s:
        if await users.get_user_by_email(s, email) is not None:
            raise ConflictError("email already registered")

    org_id = uuid7()
    workspace = org_name or f"{name}'s workspace"
    password_hash = hash_password(password)
    async with tenant_session(org_id=org_id) as s:
        user = await users.create_user(s, email=email, name=name, password_hash=password_hash)
        await orgs.create_org_with_id(s, org_id=org_id, name=workspace)
        await orgs.create_membership(s, org_id=org_id, user_id=user.id, role=Role.OWNER.value)
        await audit.write_audit(
            s, org_id=org_id, actor_user_id=user.id, action="user.signup", ip=ip
        )
        return await _issue_tokens(s, user_id=user.id, org_id=org_id, role=Role.OWNER.value, ip=ip)


async def login(
    *, email: str, password: str, ip: str | None = None, user_agent: str | None = None
) -> IssuedTokens:
    email = email.lower()
    async with tenant_session() as s:
        user = await users.get_user_by_email(s, email)
        if user is None or user.password_hash is None:
            raise UnauthorizedError("invalid email or password")
        if not verify_password(user.password_hash, password):
            raise UnauthorizedError("invalid email or password")
        user_id = user.id

    org_id, role = await _resolve_default_org(user_id)
    async with tenant_session(org_id=org_id, user_id=user_id) as s:
        await audit.write_audit(s, org_id=org_id, actor_user_id=user_id, action="user.login", ip=ip)
        return await _issue_tokens(
            s, user_id=user_id, org_id=org_id, role=role, ip=ip, user_agent=user_agent
        )


async def refresh(
    *, raw_refresh: str | None, ip: str | None = None, user_agent: str | None = None
) -> IssuedTokens:
    if not raw_refresh:
        raise UnauthorizedError("missing refresh token")
    token_hash = hash_token(raw_refresh)
    # Detect state in one transaction; consume (rotate) it here if valid.
    async with tenant_session() as s:
        sess = await users.get_session_by_hash(s, token_hash)
        if sess is None:
            raise UnauthorizedError("invalid refresh token")
        reused = sess.revoked_at is not None
        expired = sess.expires_at <= now_utc()
        old_id = sess.id
        user_id = sess.user_id
        if not reused and not expired:
            sess.revoked_at = now_utc()  # rotate: consume the old session (committed here)

    if reused:
        # Revoke the whole family in its own committed transaction, then reject.
        async with tenant_session() as s:
            await users.revoke_session_family(s, old_id)
        raise UnauthorizedError("refresh token reuse detected")
    if expired:
        raise UnauthorizedError("refresh token expired")

    org_id, role = await _resolve_default_org(user_id)
    async with tenant_session(org_id=org_id, user_id=user_id) as s:
        return await _issue_tokens(
            s,
            user_id=user_id,
            org_id=org_id,
            role=role,
            rotated_from=old_id,
            ip=ip,
            user_agent=user_agent,
        )


async def logout(*, raw_refresh: str | None) -> None:
    if not raw_refresh:
        return
    token_hash = hash_token(raw_refresh)
    async with tenant_session() as s:
        sess = await users.get_session_by_hash(s, token_hash)
        if sess is not None and sess.revoked_at is None:
            sess.revoked_at = now_utc()


async def _resolve_default_org(user_id: uuid.UUID) -> tuple[uuid.UUID, str]:
    async with tenant_session(user_id=user_id) as s:
        memberships = await orgs.list_memberships_for_user(s, user_id)
    if not memberships:
        raise ForbiddenError("user has no organization membership")
    membership = _pick_default_membership(memberships)
    return membership.org_id, membership.role
