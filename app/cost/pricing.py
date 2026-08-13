"""Token/cost accounting for LLM usage ([09] cost governance, ADR-0016).

Pure functions over primitive usage fields (no provider or gateway imports, so
there is no import cycle). Cost is an **estimate** from a configured price table;
where a model's price is unknown the estimate is ``0`` rather than a guess. Real
provider usage is never fabricated — the pipeline passes through whatever the
provider reported (the fake provider reports deterministic counts).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal

from app.core.config import get_settings


def _price_for(model: str) -> tuple[Decimal, Decimal]:
    """Return (input_per_1k, output_per_1k) USD for a model; (0,0) if unknown."""
    raw = get_settings().llm_price_per_1k.get(model)
    if not raw:
        return Decimal(0), Decimal(0)
    parts = raw.split(",")
    if len(parts) != 2:
        return Decimal(0), Decimal(0)
    try:
        return Decimal(parts[0].strip()), Decimal(parts[1].strip())
    except (ArithmeticError, ValueError):
        return Decimal(0), Decimal(0)


def estimate_cost_usd(model: str, input_tokens: int, output_tokens: int) -> Decimal:
    """Best-effort USD cost estimate for one call, rounded to 4dp."""
    in_price, out_price = _price_for(model)
    cost = (Decimal(input_tokens) * in_price + Decimal(output_tokens) * out_price) / Decimal(1000)
    return cost.quantize(Decimal("0.0001"))


@dataclass
class UsageAccumulator:
    """Sums token usage + estimated cost across the LLM calls of a single run."""

    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: Decimal = field(default_factory=lambda: Decimal("0.0000"))

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens

    def add(self, model: str, input_tokens: int, output_tokens: int) -> None:
        self.input_tokens += input_tokens
        self.output_tokens += output_tokens
        self.cost_usd = (
            self.cost_usd + estimate_cost_usd(model, input_tokens, output_tokens)
        ).quantize(Decimal("0.0001"))
