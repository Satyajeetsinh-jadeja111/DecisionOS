"""RBAC role enum (Owner / Member / Viewer) — [02 §2.6], [08 B.2]."""

from __future__ import annotations

from enum import Enum


class Role(str, Enum):
    OWNER = "owner"
    MEMBER = "member"
    VIEWER = "viewer"


ROLE_VALUES: tuple[str, ...] = tuple(r.value for r in Role)
