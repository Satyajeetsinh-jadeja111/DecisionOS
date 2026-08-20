"""Async session factory + tenant-scoped session (transaction-local RLS context).

The runtime connects as the **non-privileged app role** (ADR-0015). Tenant context
is set with ``set_config(..., true)`` — the ``true`` makes it **transaction-local**,
so it is discarded at COMMIT/ROLLBACK and can never leak across pooled connections.

Two GUCs (O-7):
- ``app.current_org``  — the active organization; org-owned tables enforce it.
- ``app.current_user`` — the authenticated user; lets a user read their own
  ``membership`` rows before an org is chosen (bootstrap), without weakening
  org-RLS. User-scoped auth tables (user/auth_session/auth_identity) are not under
  org-RLS and are always filtered by user id / token in the query.

Contexts are only ever set from a **verified JWT claim** (API) or **trusted job
data** (worker) — never from a raw client header.
"""

from __future__ import annotations

import uuid
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from functools import lru_cache

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.store.engine import get_engine

ORG_GUC = "app.current_org"
USER_GUC = "app.current_user"
INVITE_GUC = "app.invite_token"
SHARE_GUC = "app.share_token"  # token-scoped read of a single shared report (M1.2)
_ALLOWED_GUCS = frozenset({ORG_GUC, USER_GUC, INVITE_GUC, SHARE_GUC})


async def set_local_guc(session: AsyncSession, key: str, value: str) -> None:
    """Set a transaction-local GUC (only the known tenant/invite GUCs are allowed)."""
    if key not in _ALLOWED_GUCS:
        raise ValueError(f"disallowed GUC: {key!r}")
    await session.execute(text(f"SELECT set_config('{key}', :v, true)"), {"v": value})


@lru_cache
def get_sessionmaker() -> async_sessionmaker[AsyncSession]:
    """Cached session factory bound to the app-role engine."""
    return async_sessionmaker(get_engine(), expire_on_commit=False)


@asynccontextmanager
async def tenant_session(
    org_id: uuid.UUID | None = None, user_id: uuid.UUID | None = None
) -> AsyncIterator[AsyncSession]:
    """Yield a session in a transaction with the given tenant/user context set."""
    maker = get_sessionmaker()
    async with maker() as session, session.begin():
        if user_id is not None:
            await session.execute(
                text(f"SELECT set_config('{USER_GUC}', :uid, true)"),
                {"uid": str(user_id)},
            )
        if org_id is not None:
            await session.execute(
                text(f"SELECT set_config('{ORG_GUC}', :org, true)"),
                {"org": str(org_id)},
            )
        yield session


@asynccontextmanager
async def share_session(token_hash: str) -> AsyncIterator[AsyncSession]:
    """Yield a session whose ``app.share_token`` GUC is set (no org/user context).

    The token-scoped RLS policy (migration 0003) exposes exactly the one shared
    report/share whose ``token_hash`` matches — used by the public share endpoint,
    which has no authenticated tenant. The runtime app role is still non-privileged;
    RLS blocks everything except the matching share.
    """
    maker = get_sessionmaker()
    async with maker() as session, session.begin():
        # Pin a valid-but-non-matching org context (the nil UUID). A pooled connection
        # can carry ``app.current_org = ''`` reverted from a prior tenant transaction
        # (a custom GUC reverts to empty string, not NULL, once it has been set), and
        # the tenant RLS policies cast it via ``::uuid`` — an empty string raises
        # "invalid input syntax for type uuid". The nil UUID keeps those policies
        # well-defined (they match no real org) while the share-token policy grants
        # access to exactly the shared row. (Transaction-local: discarded at COMMIT.)
        await session.execute(
            text(f"SELECT set_config('{ORG_GUC}', '00000000-0000-0000-0000-000000000000', true)")
        )
        await session.execute(
            text(f"SELECT set_config('{SHARE_GUC}', :t, true)"), {"t": token_hash}
        )
        yield session
