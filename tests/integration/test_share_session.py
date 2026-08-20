"""Regression: the public-share session must establish a castable org context.

A pooled connection can carry ``app.current_org = ''`` reverted from a prior tenant
transaction; the tenant RLS policies cast that GUC via ``::uuid``, so an empty string
raises "invalid input syntax for type uuid". ``share_session`` must pin a valid
(nil) org so the public share endpoint never hits that cast error. The pipeline E2E
share test doesn't catch this because tests use ``NullPool`` (fresh connection → the
GUC is truly unset/NULL, which casts fine); this test asserts the invariant directly.
"""

from __future__ import annotations

from sqlalchemy import text

from app.store.session import share_session

NIL_UUID = "00000000-0000-0000-0000-000000000000"


async def test_share_session_pins_castable_org_context() -> None:
    async with share_session("deadbeef") as s:
        org = await s.scalar(text("SELECT current_setting('app.current_org', true)"))
        token = await s.scalar(text("SELECT current_setting('app.share_token', true)"))
        # Never '' (which would raise on ::uuid in the tenant policies); a valid nil UUID.
        assert org == NIL_UUID
        assert token == "deadbeef"
        # Prove the cast the RLS policies perform actually succeeds under this context.
        casted = await s.scalar(text("SELECT current_setting('app.current_org', true)::uuid"))
        assert str(casted) == NIL_UUID
