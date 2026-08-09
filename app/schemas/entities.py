"""Response/request schemas for orgs, users, memberships, invitations."""

from __future__ import annotations

import uuid

from pydantic import BaseModel, ConfigDict, field_validator

from app.core.roles import ROLE_VALUES


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    email: str
    name: str


class OrgResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    name: str
    plan: str


class OrgUpdateRequest(BaseModel):
    name: str


class MeResponse(BaseModel):
    user: UserResponse
    org: OrgResponse
    role: str


class MemberResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    user_id: uuid.UUID
    role: str


class InviteRequest(BaseModel):
    email: str
    role: str

    @field_validator("role")
    @classmethod
    def _valid_role(cls, value: str) -> str:
        if value not in ROLE_VALUES:
            raise ValueError(f"role must be one of {ROLE_VALUES}")
        return value


class InviteResponse(BaseModel):
    id: uuid.UUID
    email: str
    role: str
    # The single-use token is returned once so the caller can build the invite link.
    token: str


class AcceptInviteResponse(BaseModel):
    org_id: uuid.UUID
    role: str
