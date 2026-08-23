"""Aggregate v1 API routers."""

from __future__ import annotations

from fastapi import APIRouter

from app.api.account import invites_router, me_router, org_router
from app.api.auth import router as auth_router
from app.api.billing import router as billing_router
from app.api.decisions import router as decisions_router
from app.api.health import router as health_router
from app.api.runs import router as runs_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(auth_router)
api_router.include_router(me_router)
api_router.include_router(org_router)
api_router.include_router(invites_router)
api_router.include_router(decisions_router)
api_router.include_router(runs_router)
api_router.include_router(billing_router)
