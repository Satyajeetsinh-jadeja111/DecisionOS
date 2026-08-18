"""DB-enforced append-only / read-only guarantees for the non-privileged app role
(regression for the migration-0004 grant fix).

`evidence` and `run_event` are append-only; `source` is global read-only reference
data. These must be enforced by GRANTs at the database layer — not merely by the
application — so a bug or a compromised code path using the runtime role cannot
tamper with provenance/evidence or inject cross-tenant reference data.
"""

from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.exc import ProgrammingError

from app.store.session import tenant_session
from tests.integration.helpers import seed_org


async def _denied(org_id: object, sql: str) -> bool:
    """Run one statement as the app role; return True iff permission was denied."""
    try:
        async with tenant_session(org_id=org_id) as s:  # type: ignore[arg-type]
            await s.execute(text(sql))
        return False
    except ProgrammingError as exc:
        return "permission denied" in str(exc).lower()


async def test_append_only_and_source_are_db_enforced() -> None:
    org_id, _user_id = await seed_org("immutco")

    # Append-only: evidence / run_event reject UPDATE and DELETE.
    assert await _denied(org_id, "UPDATE evidence SET statement='x'")
    assert await _denied(org_id, "DELETE FROM evidence")
    assert await _denied(org_id, "UPDATE run_event SET level='x'")
    assert await _denied(org_id, "DELETE FROM run_event")

    # Global reference data: source is read-only for the runtime role.
    assert await _denied(
        org_id, "INSERT INTO source(id, key, name) VALUES (gen_random_uuid(), 'x', 'x')"
    )
    assert await _denied(org_id, "UPDATE source SET name='x'")

    # Control: a normal tenant table is still mutable (0 rows, but permitted).
    assert not await _denied(org_id, "UPDATE decision SET title='x' WHERE false")
