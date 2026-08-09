"""User, session, and identity repository (user-scoped tables; no org-RLS)."""

from __future__ import annotations

import datetime as dt
import uuid

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import AuthIdentity, AuthSession, User


async def get_user_by_email(session: AsyncSession, email: str) -> User | None:
    result = await session.execute(select(User).where(User.email == email))
    return result.scalar_one_or_none()


async def get_user_by_id(session: AsyncSession, user_id: uuid.UUID) -> User | None:
    return await session.get(User, user_id)


async def create_user(
    session: AsyncSession, *, email: str, name: str, password_hash: str | None
) -> User:
    user = User(email=email, name=name, password_hash=password_hash)
    session.add(user)
    await session.flush()
    return user


async def create_session(
    session: AsyncSession,
    *,
    user_id: uuid.UUID,
    refresh_token_hash: str,
    expires_at: dt.datetime,
    ip: str | None = None,
    user_agent: str | None = None,
    rotated_from: uuid.UUID | None = None,
) -> AuthSession:
    row = AuthSession(
        user_id=user_id,
        refresh_token_hash=refresh_token_hash,
        expires_at=expires_at,
        ip=ip,
        user_agent=user_agent,
        rotated_from=rotated_from,
    )
    session.add(row)
    await session.flush()
    return row


async def get_session_by_hash(session: AsyncSession, refresh_token_hash: str) -> AuthSession | None:
    result = await session.execute(
        select(AuthSession).where(AuthSession.refresh_token_hash == refresh_token_hash)
    )
    return result.scalar_one_or_none()


async def revoke_session_family(session: AsyncSession, session_id: uuid.UUID) -> None:
    """Revoke every session reachable via the ``rotated_from`` chain (both directions)."""
    await session.execute(
        text(
            "WITH RECURSIVE fam AS ("
            "  SELECT id, rotated_from FROM auth_session WHERE id = :sid"
            "  UNION"
            "  SELECT s.id, s.rotated_from FROM auth_session s JOIN fam"
            "    ON s.rotated_from = fam.id OR s.id = fam.rotated_from"
            ") "
            "UPDATE auth_session SET revoked_at = now() "
            "WHERE id IN (SELECT id FROM fam) AND revoked_at IS NULL"
        ),
        {"sid": str(session_id)},
    )


async def revoke_all_user_sessions(session: AsyncSession, user_id: uuid.UUID) -> None:
    await session.execute(
        text(
            "UPDATE auth_session SET revoked_at = now() WHERE user_id = :uid AND revoked_at IS NULL"
        ),
        {"uid": str(user_id)},
    )


async def get_identity(
    session: AsyncSession, provider: str, provider_subject: str
) -> AuthIdentity | None:
    result = await session.execute(
        select(AuthIdentity).where(
            AuthIdentity.provider == provider,
            AuthIdentity.provider_subject == provider_subject,
        )
    )
    return result.scalar_one_or_none()


async def create_identity(
    session: AsyncSession, *, user_id: uuid.UUID, provider: str, provider_subject: str
) -> AuthIdentity:
    identity = AuthIdentity(user_id=user_id, provider=provider, provider_subject=provider_subject)
    session.add(identity)
    await session.flush()
    return identity
