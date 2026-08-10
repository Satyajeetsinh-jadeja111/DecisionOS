"""Decision request/response schemas."""

from __future__ import annotations

import datetime as dt
import uuid
from typing import Any

from pydantic import BaseModel, ConfigDict


class DecisionCreate(BaseModel):
    domain_key: str = "property"
    title: str
    inputs: dict[str, Any]


class DecisionUpdate(BaseModel):
    title: str


class DecisionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    domain_key: str
    title: str
    inputs: dict[str, Any]
    subject: dict[str, Any]
    status: str
    created_at: dt.datetime
