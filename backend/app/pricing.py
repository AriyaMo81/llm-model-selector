"""Token usage and monthly cost estimation.

Prices in the catalog are USD per 1,000,000 tokens and are SAMPLES.
"""

from __future__ import annotations

from pydantic import BaseModel, Field

from app.models import ModelSpec, UserNeeds

TOKENS_PER_PRICE_UNIT = 1_000_000


class CostBreakdown(BaseModel):
    """Transparent view of how the monthly cost was computed."""

    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)
    total_tokens: int = Field(ge=0)
    required_context: int = Field(gt=0)
    input_cost: float = Field(ge=0)
    output_cost: float = Field(ge=0)
    monthly_cost: float = Field(ge=0)


def monthly_tokens(needs: UserNeeds) -> tuple[int, int]:
    """Return (input_tokens, output_tokens) consumed in one month."""
    return needs.requests * needs.input_tokens, needs.requests * needs.output_tokens


def required_context(needs: UserNeeds) -> int:
    """One request must fit input + output inside the context window."""
    return needs.input_tokens + needs.output_tokens


def estimate_cost(model: ModelSpec, needs: UserNeeds) -> CostBreakdown:
    """monthly_cost = input_cost + output_cost."""
    total_in, total_out = monthly_tokens(needs)
    input_cost = total_in / TOKENS_PER_PRICE_UNIT * model.price_in
    output_cost = total_out / TOKENS_PER_PRICE_UNIT * model.price_out

    return CostBreakdown(
        input_tokens=total_in,
        output_tokens=total_out,
        total_tokens=total_in + total_out,
        required_context=required_context(needs),
        input_cost=round(input_cost, 4),
        output_cost=round(output_cost, 4),
        monthly_cost=round(input_cost + output_cost, 4),
    )