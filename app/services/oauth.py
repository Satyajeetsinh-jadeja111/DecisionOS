"""OAuth/OIDC login service (provider-agnostic).

State + nonce + PKCE verifier are held in Redis between the redirect and the
callback (short TTL). On callback the code is exchanged and validated by the
provider adapter, then the identity is linked/created and tokens are issued.
"""

from __future__ import annotations

import json

from uuid6 import uuid7

from app.core.errors import UnauthorizedError
from app.core.oauth import OIDCIdentity, get_provider
from app.core.roles import Role
from app.services.auth import IssuedTokens, _issue_tokens, _resolve_default_org
from app.store.redis import get_redis
from app.store.repositories import audit, orgs, users
from app.store.session import tenant_session

_STATE_PREFIX = "oauth:state:"
_STATE_TTL_SECONDS = 600


async def begin_login(provider_name: str, redirect_uri: str) -> str:
    """Return the provider authorization URL; persist state/nonce/verifier in Redis."""
    provider = get_provider(provider_name)
    req = provider.authorization_request(redirect_uri)
    await get_redis().set(
        _STATE_PREFIX + req.state,
        json.dumps(
            {
                "nonce": req.nonce,
                "verifier": req.code_verifier,
                "provider": provider_name,
                "redirect_uri": redirect_uri,
            }
        ),
        ex=_STATE_TTL_SECONDS,
    )
    return req.url


async def complete_login(
    provider_name: str, *, code: str, state: str, ip: str | None = None
) -> IssuedTokens:
    redis = get_redis()
    raw = await redis.get(_STATE_PREFIX + state)
    if raw is None:
        raise UnauthorizedError("invalid or expired oauth state")
    await redis.delete(_STATE_PREFIX + state)
    data = json.loads(raw)
    if data["provider"] != provider_name:
        raise UnauthorizedError("oauth provider mismatch")
    provider = get_provider(provider_name)
    identity = await provider.exchange_code(
        code=code,
        code_verifier=data["verifier"],
        redirect_uri=data["redirect_uri"],
        nonce=data["nonce"],
    )
    return await _login_with_identity(identity, ip=ip)


async def _login_with_identity(identity: OIDCIdentity, *, ip: str | None) -> IssuedTokens:
    # Resolve or link the user (user-scoped tables — no org context needed).
    async with tenant_session() as s:
        existing = await users.get_identity(s, identity.provider, identity.subject)
        if existing is not None:
            user_id = existing.user_id
        else:
            user = await users.get_user_by_email(s, identity.email)
            if user is not None:
                await users.create_identity(
                    s,
                    user_id=user.id,
                    provider=identity.provider,
                    provider_subject=identity.subject,
                )
                user_id = user.id
            else:
                user_id = None

    if user_id is not None:
        org_id, role = await _resolve_default_org(user_id)
        async with tenant_session(org_id=org_id, user_id=user_id) as s:
            await audit.write_audit(
                s, org_id=org_id, actor_user_id=user_id, action="user.oauth_login", ip=ip
            )
            return await _issue_tokens(s, user_id=user_id, org_id=org_id, role=role, ip=ip)

    # New user: create user + personal org + owner membership + identity.
    org_id = uuid7()
    async with tenant_session(org_id=org_id) as s:
        new_user = await users.create_user(
            s, email=identity.email, name=identity.name, password_hash=None
        )
        await orgs.create_org_with_id(s, org_id=org_id, name=f"{identity.name}'s workspace")
        await orgs.create_membership(s, org_id=org_id, user_id=new_user.id, role=Role.OWNER.value)
        await users.create_identity(
            s, user_id=new_user.id, provider=identity.provider, provider_subject=identity.subject
        )
        await audit.write_audit(
            s, org_id=org_id, actor_user_id=new_user.id, action="user.oauth_signup", ip=ip
        )
        return await _issue_tokens(
            s, user_id=new_user.id, org_id=org_id, role=Role.OWNER.value, ip=ip
        )
