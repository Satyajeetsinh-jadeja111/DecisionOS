"""Organization, membership, and invitation repository (org-owned; org-RLS)."""

from __future__ import annotations

import datetime as dt
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Invitation, Membership, Organization


async def create_org(session: AsyncSession, *, name: str) -> Organization:
    org = Organization(name=name)
    session.add(org)
    await session.flush()
    return org


async def create_org_with_id(
    session: AsyncSession, *, org_id: uuid.UUID, name: str
) -> Organization:
    """Create an org with a caller-supplied id.

    Used at signup so the RLS ``WITH CHECK`` passes when the tenant context is
    pre-set to the new org's id.
    """
    org = Organization(id=org_id, name=name)
    session.add(org)
    await session.flush()
    return org


async def get_org(session: AsyncSession, org_id: uuid.UUID) -> Organization | None:
    return await session.get(Organization, org_id)


async def create_membership(
    session: AsyncSession, *, org_id: uuid.UUID, user_id: uuid.UUID, role: str
) -> Membership:
    membership = Membership(org_id=org_id, user_id=user_id, role=role)
    session.add(membership)
    await session.flush()
    return membership


async def get_membership(
    session: AsyncSession, *, org_id: uuid.UUID, user_id: uuid.UUID
) -> Membership | None:
    result = await session.execute(
        select(Membership).where(Membership.org_id == org_id, Membership.user_id == user_id)
    )
    return result.scalar_one_or_none()


async def list_memberships_for_user(session: AsyncSession, user_id: uuid.UUID) -> list[Membership]:
    """Requires app.current_user to be set (bootstrap path, O-7)."""
    result = await session.execute(select(Membership).where(Membership.user_id == user_id))
    return list(result.scalars().all())


async def list_members(session: AsyncSession, org_id: uuid.UUID) -> list[Membership]:
    result = await session.execute(select(Membership).where(Membership.org_id == org_id))
    return list(result.scalars().all())


async def create_invitation(
    session: AsyncSession,
    *,
    org_id: uuid.UUID,
    email: str,
    role: str,
    token_hash: str,
    expires_at: dt.datetime,
) -> Invitation:
    invitation = Invitation(
        org_id=org_id, email=email, role=role, token_hash=token_hash, expires_at=expires_at
    )
    session.add(invitation)
    await session.flush()
    return invitation


async def get_invitation_by_token_hash(session: AsyncSession, token_hash: str) -> Invitation | None:
    result = await session.execute(select(Invitation).where(Invitation.token_hash == token_hash))
    return result.scalar_one_or_none()
