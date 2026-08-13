"""Source (global reference metadata) repository — read-only at runtime.

Sources are seeded by migration (ops). The runtime app role has SELECT only.
"""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Source


async def get_by_key(session: AsyncSession, key: str) -> Source | None:
    result = await session.execute(select(Source).where(Source.key == key))
    return result.scalar_one_or_none()
