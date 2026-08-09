"""Account routers: /me, /org, /org/members, /org/invites, /invites/{token}/accept."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import Principal, get_principal, rate_limit_api, require_manage
from app.schemas.entities import (
    AcceptInviteResponse,
    InviteRequest,
    InviteResponse,
    MemberResponse,
    MeResponse,
    OrgResponse,
    OrgUpdateRequest,
    UserResponse,
)
from app.services import org as org_service

me_router = APIRouter(tags=["account"])
org_router = APIRouter(prefix="/org", tags=["org"])
invites_router = APIRouter(prefix="/invites", tags=["org"])


@me_router.get("/me", response_model=MeResponse)
async def get_me(principal: Principal = Depends(rate_limit_api)) -> MeResponse:
    user, org = await org_service.get_me(user_id=principal.user_id, org_id=principal.org_id)
    return MeResponse(
        user=UserResponse.model_validate(user),
        org=OrgResponse.model_validate(org),
        role=principal.role,
    )


@org_router.get("", response_model=OrgResponse)
async def get_org(principal: Principal = Depends(rate_limit_api)) -> OrgResponse:
    org = await org_service.get_org(principal.org_id)
    return OrgResponse.model_validate(org)


@org_router.patch("", response_model=OrgResponse)
async def update_org(
    body: OrgUpdateRequest, principal: Principal = Depends(require_manage)
) -> OrgResponse:
    org = await org_service.update_org(
        org_id=principal.org_id, actor_user_id=principal.user_id, name=body.name
    )
    return OrgResponse.model_validate(org)


@org_router.get("/members", response_model=list[MemberResponse])
async def list_members(principal: Principal = Depends(rate_limit_api)) -> list[MemberResponse]:
    members = await org_service.list_members(principal.org_id)
    return [MemberResponse.model_validate(m) for m in members]


@org_router.post("/invites", response_model=InviteResponse)
async def create_invite(
    body: InviteRequest, principal: Principal = Depends(require_manage)
) -> InviteResponse:
    invitation, raw_token = await org_service.create_invitation(
        org_id=principal.org_id,
        actor_user_id=principal.user_id,
        email=body.email,
        role=body.role,
    )
    return InviteResponse(
        id=invitation.id, email=invitation.email, role=invitation.role, token=raw_token
    )


@invites_router.post("/{token}/accept", response_model=AcceptInviteResponse)
async def accept_invite(
    token: str, principal: Principal = Depends(get_principal)
) -> AcceptInviteResponse:
    org_id, role = await org_service.accept_invitation(user_id=principal.user_id, raw_token=token)
    return AcceptInviteResponse(org_id=org_id, role=role)
