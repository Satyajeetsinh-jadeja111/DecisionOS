"""Claim + claim↔evidence repository — org-RLS.

Provenance is first-class: a claim is only ever linked to evidence that belongs to
the same run/org, so ``verdict → claim → evidence → source`` is fully traceable.
"""

from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Claim, ClaimEvidence, Evidence


async def add_claim(
    session: AsyncSession,
    *,
    run_id: uuid.UUID,
    org_id: uuid.UUID,
    statement: str,
    checklist_item: str | None = None,
    stance: str | None = None,
) -> Claim:
    claim = Claim(
        run_id=run_id,
        org_id=org_id,
        statement=statement,
        checklist_item=checklist_item,
        stance=stance,
    )
    session.add(claim)
    await session.flush()
    return claim


async def link_evidence(
    session: AsyncSession,
    *,
    claim_id: uuid.UUID,
    evidence_id: uuid.UUID,
    org_id: uuid.UUID,
    relation: str,
) -> ClaimEvidence:
    link = ClaimEvidence(
        claim_id=claim_id, evidence_id=evidence_id, org_id=org_id, relation=relation
    )
    session.add(link)
    await session.flush()
    return link


async def list_for_run(session: AsyncSession, run_id: uuid.UUID) -> list[Claim]:
    result = await session.execute(
        select(Claim).where(Claim.run_id == run_id).order_by(Claim.created_at)
    )
    return list(result.scalars().all())


async def evidence_for_claim(session: AsyncSession, claim_id: uuid.UUID) -> list[Evidence]:
    """Return the evidence linked to a claim (for provenance rendering)."""
    result = await session.execute(
        select(Evidence)
        .join(ClaimEvidence, ClaimEvidence.evidence_id == Evidence.id)
        .where(ClaimEvidence.claim_id == claim_id)
        .order_by(Evidence.created_at)
    )
    return list(result.scalars().all())
