"""Decision CRUD router (M1.1). Runs/evidence/reports/outcomes are M1.2+."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends

from app.api.deps import Principal, rate_limit_api, require_write
from app.schemas.decision import DecisionCreate, DecisionResponse, DecisionUpdate
from app.services import decision as decision_service

router = APIRouter(prefix="/decisions", tags=["decisions"])


@router.post("", response_model=DecisionResponse, status_code=201)
async def create_decision(
    body: DecisionCreate, principal: Principal = Depends(require_write)
) -> DecisionResponse:
    decision = await decision_service.create_decision(
        org_id=principal.org_id,
        actor_user_id=principal.user_id,
        domain_key=body.domain_key,
        title=body.title,
        inputs=body.inputs,
    )
    return DecisionResponse.model_validate(decision)


@router.get("", response_model=list[DecisionResponse])
async def list_decisions(
    principal: Principal = Depends(rate_limit_api),
) -> list[DecisionResponse]:
    decisions = await decision_service.list_decisions(org_id=principal.org_id)
    return [DecisionResponse.model_validate(d) for d in decisions]


@router.get("/{decision_id}", response_model=DecisionResponse)
async def get_decision(
    decision_id: uuid.UUID, principal: Principal = Depends(rate_limit_api)
) -> DecisionResponse:
    decision = await decision_service.get_decision(org_id=principal.org_id, decision_id=decision_id)
    return DecisionResponse.model_validate(decision)


@router.patch("/{decision_id}", response_model=DecisionResponse)
async def update_decision(
    decision_id: uuid.UUID,
    body: DecisionUpdate,
    principal: Principal = Depends(require_write),
) -> DecisionResponse:
    decision = await decision_service.update_decision(
        org_id=principal.org_id,
        actor_user_id=principal.user_id,
        decision_id=decision_id,
        title=body.title,
    )
    return DecisionResponse.model_validate(decision)


@router.delete("/{decision_id}", status_code=204)
async def delete_decision(
    decision_id: uuid.UUID, principal: Principal = Depends(require_write)
) -> None:
    await decision_service.delete_decision(
        org_id=principal.org_id, actor_user_id=principal.user_id, decision_id=decision_id
    )
