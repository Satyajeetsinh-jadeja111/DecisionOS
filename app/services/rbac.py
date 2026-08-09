"""Minimal RBAC policy (Owner / Member / Viewer) — [02 §2.6], [08 B.2].

Pure policy functions; enforcement happens server-side in api dependencies.
"""

from __future__ import annotations

from app.core.roles import Role

_VIEW = {Role.OWNER.value, Role.MEMBER.value, Role.VIEWER.value}
_WRITE = {Role.OWNER.value, Role.MEMBER.value}
_MANAGE = {Role.OWNER.value}


def can_view(role: str) -> bool:
    return role in _VIEW


def can_write(role: str) -> bool:
    """Create/run decisions, share/export (Owner + Member)."""
    return role in _WRITE


def can_manage_org(role: str) -> bool:
    """Manage org/billing/members (Owner only)."""
    return role in _MANAGE
