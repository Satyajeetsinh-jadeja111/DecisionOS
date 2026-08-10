"""Decision service: create/read/list/update/soft-delete under the caller's tenant
context. Property inputs are validated by the domain config; invalid inputs raise
(422) and are never persisted (D-5). Mutations write audit rows.
"""

from __future__ import annotations

import uuid

from app.core.errors import NotFoundError, UnprocessableError
from app.core.security import now_utc
from app.domain import get_domain
from app.models import Decision
from app.store.repositories import audit
from app.store.repositories import decisions as decisions_repo
from app.store.session import tenant_session


async def create_decision(
    *,
    org_id: uuid.UUID,
    actor_user_id: uuid.UUID,
    domain_key: str,
    title: str,
    inputs: dict[str, object],
) -> Decision:
    try:
        domain = get_domain(domain_key)
    except KeyError as exc:
        raise UnprocessableError(f"unknown domain: {domain_key}") from exc
    # Raises pydantic ValidationError (-> 422) on invalid input; nothing persisted.
    validated_inputs, subject = domain.validate_inputs(inputs)

    async with tenant_session(org_id=org_id) as s:
        decision = await decisions_repo.create(
            s,
            org_id=org_id,
            domain_key=domain_key,
            title=title,
            inputs=validated_inputs,
            subject=subject,
            status="ready",
        )
        await audit.write_audit(
            s,
            org_id=org_id,
            actor_user_id=actor_user_id,
            action="decision.create",
            entity_type="decision",
            entity_id=decision.id,
            after={"title": title},
        )
        return decision


async def get_decision(*, org_id: uuid.UUID, decision_id: uuid.UUID) -> Decision:
    async with tenant_session(org_id=org_id) as s:
        decision = await decisions_repo.get(s, decision_id)
        if decision is None or decision.deleted_at is not None:
            raise NotFoundError("decision not found")
        return decision


async def list_decisions(*, org_id: uuid.UUID) -> list[Decision]:
    async with tenant_session(org_id=org_id) as s:
        return await decisions_repo.list_for_org(s, org_id)


async def update_decision(
    *, org_id: uuid.UUID, actor_user_id: uuid.UUID, decision_id: uuid.UUID, title: str
) -> Decision:
    async with tenant_session(org_id=org_id) as s:
        decision = await decisions_repo.get(s, decision_id)
        if decision is None or decision.deleted_at is not None:
            raise NotFoundError("decision not found")
        before = {"title": decision.title}
        decision.title = title
        await s.flush()
        await audit.write_audit(
            s,
            org_id=org_id,
            actor_user_id=actor_user_id,
            action="decision.update",
            entity_type="decision",
            entity_id=decision.id,
            before=before,
            after={"title": title},
        )
        return decision


async def delete_decision(
    *, org_id: uuid.UUID, actor_user_id: uuid.UUID, decision_id: uuid.UUID
) -> None:
    async with tenant_session(org_id=org_id) as s:
        decision = await decisions_repo.get(s, decision_id)
        if decision is None or decision.deleted_at is not None:
            raise NotFoundError("decision not found")
        decision.deleted_at = now_utc()
        await s.flush()
        await audit.write_audit(
            s,
            org_id=org_id,
            actor_user_id=actor_user_id,
            action="decision.delete",
            entity_type="decision",
            entity_id=decision.id,
        )
