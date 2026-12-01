"""Domain models for the LLM model selector.

These Pydantic models describe the catalog entries, the user's
requirements, and the ranked recommendations returned by the API.
"""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field


class ModelKind(str, Enum):
    """Where a model runs."""

    LOCAL = "local"
    CLOUD = "cloud"


class TaskType(str, Enum):
    """Supported product features."""

    SUMMARIZATION = "summarization"
    QA = "qa"
    CONTENT = "content"
    CODING = "coding"


class PrivacyLevel(str, Enum):
    """How sensitive the processed data is."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class ModelSpec(BaseModel):
    """A single model entry in the catalog."""

    name: str
    kind: ModelKind
    context_window: int = Field(gt=0, description="Max tokens (input + output)")
    min_ram_gb: float = Field(ge=0, description="Only relevant for local models")
    price_in: float = Field(ge=0, description="USD per 1M input tokens")
    price_out: float = Field(ge=0, description="USD per 1M output tokens")
    strengths: dict[TaskType, float] = Field(
        description="Estimated quality per task, from 0.0 to 1.0"
    )


class UserNeeds(BaseModel):
    """Requirements submitted by the user."""

    task: TaskType
    privacy: PrivacyLevel = PrivacyLevel.MEDIUM
    ram_gb: float = Field(default=16, gt=0)
    requests: int = Field(default=10_000, ge=1)
    input_tokens: int = Field(default=1_500, ge=1)
    output_tokens: int = Field(default=300, ge=1)
    budget: float = Field(default=100, ge=0, description="Monthly budget in USD")


class Recommendation(BaseModel):
    """A scored model with human-readable reasoning."""

    model: ModelSpec
    score: float
    monthly_cost: float
    pros: list[str] = Field(default_factory=list)
    limits: list[str] = Field(default_factory=list)
    breakdown: dict[str, float] = Field(
        default_factory=dict,
        description="Signed points per criterion: quality/privacy/ram/context/cost",
    )