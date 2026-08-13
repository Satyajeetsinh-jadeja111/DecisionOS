"""Cost-governance errors."""

from __future__ import annotations


class BudgetExceededError(Exception):
    """A run exceeded its per-run token budget ([09], ADR-0016)."""
