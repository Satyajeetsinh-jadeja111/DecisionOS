"""Idempotency-key repository — org-RLS.

Backs idempotent run creation ([11]): a repeated ``Idempotency-Key`` with the same
request hash returns the original run; a conflicting payload under the same key is
rejected by the service (409). The ``(org_id, key)`` unique constraint makes
concurrent creation race-safe (the loser catches the IntegrityError and re-reads).
"""

from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import IdempotencyKey


async def get(session: AsyncSession, *, org_id: uuid.UUID, key: str) -> IdempotencyKey | None:
    result = await session.execute(
        select(IdempotencyKey).where(IdempotencyKey.org_id == org_id, IdempotencyKey.key == key)
    )
    return result.scalar_one_or_none()


async def claim(
    session: AsyncSession, *, org_id: uuid.UUID, key: str, request_hash: str
) -> tuple[IdempotencyKey, bool]:
    """Atomically claim an idempotency key. Returns (row, won).

    ``won`` is True iff *this* call inserted the row. A concurrent identical request
    blocks on the unique ``(org_id, key)`` index until the winner commits, then
    returns ``won=False`` with the winner's row (race-safe, no IntegrityError leaks
    into the service layer).
    """
    stmt = (
        pg_insert(IdempotencyKey)
        .values(org_id=org_id, key=key, request_hash=request_hash, run_id=None)
        .on_conflict_do_nothing(index_elements=["org_id", "key"])
        .returning(IdempotencyKey.id)
    )
    result = await session.execute(stmt)
    won = result.first() is not None
    row = await get(session, org_id=org_id, key=key)
    assert row is not None
    return row, won
