"""Shared test fixtures.

Environment defaults are set at import time (before any app module constructs
settings) so configuration is deterministic. The ``client`` fixture runs the
FastAPI lifespan and clears the cached engine/redis singletons between tests.
"""

from __future__ import annotations

import os
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

os.environ.setdefault("DECISIONOS_ENVIRONMENT", "local")
os.environ.setdefault("DECISIONOS_LOG_JSON", "false")
# Tests/CI must never call a real model: the deterministic fake provider is the only
# provider used (U-3). No local AI; no Gemini SDK/API calls in automated tests.
os.environ.setdefault("DECISIONOS_LLM_PROVIDER", "fake")


@pytest.fixture
def client() -> Iterator[TestClient]:
    """A TestClient with the app lifespan active; caches cleared on teardown."""
    # Imported lazily so the environment defaults above are applied first.
    from app.main import app
    from app.store.engine import get_engine
    from app.store.redis import get_redis

    with TestClient(app) as test_client:
        yield test_client
    get_engine.cache_clear()
    get_redis.cache_clear()
