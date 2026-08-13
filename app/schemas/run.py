"""Run / evidence / claim / report / outcome / share request+response schemas ([11])."""

from __future__ import annotations

import datetime as dt
import uuid
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict


class RunCreate(BaseModel):
    depth: Literal["shallow", "deep"] = "deep"


class RunAccepted(BaseModel):
    run_id: uuid.UUID
    status: str
    stream_url: str


class RunResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    run_id: uuid.UUID
    decision_id: uuid.UUID
    status: str
    stage: str | None = None
    verdict: str | None = None
    confidence_band: str | None = None
    trust_signals: dict[str, Any] | None = None
    coverage: dict[str, Any] | None = None
    tokens: int | None = None
    cost_usd: Decimal | None = None
    report_id: uuid.UUID | None = None
    created_at: dt.datetime
    finished_at: dt.datetime | None = None


class EvidenceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    statement: str
    value: dict[str, Any] | None = None
    source_tier: str | None = None
    freshness: str | None = None
    license: str | None = None
    extraction_certainty: str | None = None
    source_id: uuid.UUID | None = None


class ClaimEvidenceRef(BaseModel):
    id: uuid.UUID
    statement: str
    source_tier: str | None = None
    license: str | None = None


class ClaimResponse(BaseModel):
    id: uuid.UUID
    statement: str
    checklist_item: str | None = None
    stance: str | None = None
    evidence: list[ClaimEvidenceRef]


class ReportResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    run_id: uuid.UUID
    version: int
    content: dict[str, Any] | None = None


class RunEventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    stage: str | None = None
    level: str | None = None
    payload: dict[str, Any] | None = None
    created_at: dt.datetime


class OutcomeCreate(BaseModel):
    followed: bool | None = None
    result: str | None = None
    would_repeat: bool | None = None
    notes: str | None = None


class OutcomeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    run_id: uuid.UUID
    followed: bool | None = None
    result: str | None = None
    would_repeat: bool | None = None
    notes: str | None = None


class ShareCreate(BaseModel):
    expires_in_seconds: int | None = None


class ShareResponse(BaseModel):
    share_id: uuid.UUID
    share_token: str  # returned once, never persisted in raw form
    share_url: str
    expires_at: dt.datetime | None = None


class StreamTokenResponse(BaseModel):
    stream_token: str
    expires_in_seconds: int
