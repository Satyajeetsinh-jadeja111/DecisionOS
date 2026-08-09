"""Organization service: read/update org, list members, invite, accept invite.

All operations run under the caller's tenant context (org from the verified JWT).
Invitation acceptance uses the invite-token GUC so the accepting user can read the
one invitation addressed to them before they have org context (RLS-enforced).
"""

from __future__ import annotations

import datetime as dt
import secrets
import uuid

from app.core.errors import ConflictError, ForbiddenError, NotFoundError
from app.core.security import hash_token, now_utc
from app.models import Invitation, Membership, Organization, User
from app.store import session as store_session
from app.store.repositories import audit, orgs, users
from app.store.session import INVITE_GUC, ORG_GUC, tenant_session

_INVITE_TTL_DAYS = 7


async def get_org(org_id: uuid.UUID) -> Organization:
    async with tenant_session(org_id=org_id) as s:
        org = await orgs.get_org(s, org_id)
        if org is None:
            raise NotFoundError("organization not found")
        return org


async def get_me(*, user_id: uuid.UUID, org_id: uuid.UUID) -> tuple[User, Organization]:
    async with tenant_session(org_id=org_id, user_id=user_id) as s:
        user = await users.get_user_by_id(s, user_id)
        org = await orgs.get_org(s, org_id)
        if user is None or org is None:
            raise NotFoundError("account not found")
        return user, org


async def update_org(*, org_id: uuid.UUID, actor_user_id: uuid.UUID, name: str) -> Organization:
    async with tenant_session(org_id=org_id) as s:
        org = await orgs.get_org(s, org_id)
        if org is None:
            raise NotFoundError("organization not found")
        before = {"name": org.name}
        org.name = name
        await s.flush()
        await audit.write_audit(
            s,
            org_id=org_id,
            actor_user_id=actor_user_id,
            action="org.update",
            before=before,
            after={"name": name},
        )
        return org


async def list_members(org_id: uuid.UUID) -> list[Membership]:
    async with tenant_session(org_id=org_id) as s:
        return await orgs.list_members(s, org_id)


async def create_invitation(
    *, org_id: uuid.UUID, actor_user_id: uuid.UUID, email: str, role: str
) -> tuple[Invitation, str]:
    raw_token = secrets.token_urlsafe(32)
    token_hash = hash_token(raw_token)
    expires_at = now_utc() + dt.timedelta(days=_INVITE_TTL_DAYS)
    async with tenant_session(org_id=org_id) as s:
        invitation = await orgs.create_invitation(
            s,
            org_id=org_id,
            email=email.lower(),
            role=role,
            token_hash=token_hash,
            expires_at=expires_at,
        )
        await audit.write_audit(
            s,
            org_id=org_id,
            actor_user_id=actor_user_id,
            action="org.invite",
            after={"email": email.lower(), "role": role},
        )
        return invitation, raw_token


async def accept_invitation(*, user_id: uuid.UUID, raw_token: str) -> tuple[uuid.UUID, str]:
    token_hash = hash_token(raw_token)
    # Open with the user context; then reveal exactly the invited row via the invite GUC.
    async with tenant_session(user_id=user_id) as s:
        await store_session.set_local_guc(s, INVITE_GUC, token_hash)
        invitation = await orgs.get_invitation_by_token_hash(s, token_hash)
        if invitation is None:
            raise NotFoundError("invitation not found")
        if invitation.accepted_at is not None:
            raise ConflictError("invitation already accepted")
        if invitation.expires_at <= now_utc():
            raise ForbiddenError("invitation expired")
        org_id = invitation.org_id
        role = invitation.role
        # Now assume the invited org's context to write membership + mark accepted.
        await store_session.set_local_guc(s, ORG_GUC, str(org_id))
        if await orgs.get_membership(s, org_id=org_id, user_id=user_id) is not None:
            raise ConflictError("already a member")
        await orgs.create_membership(s, org_id=org_id, user_id=user_id, role=role)
        invitation.accepted_at = now_utc()
        await audit.write_audit(s, org_id=org_id, actor_user_id=user_id, action="org.invite_accept")
        return org_id, role
