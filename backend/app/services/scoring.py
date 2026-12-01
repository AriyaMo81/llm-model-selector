"""Explainable scoring engine: every point comes with a reason."""

from __future__ import annotations

from app.catalog import load_catalog
from app.schemas import ModelKind, ModelSpec, PrivacyLevel, Recommendation, UserNeeds
from app.services.pricing import CostBreakdown, estimate_cost

QUALITY_MAX = 50.0
PRIVACY_HIGH_BONUS = 25.0
PRIVACY_HIGH_PENALTY = 25.0
PRIVACY_MEDIUM_BONUS = 8.0
RAM_PENALTY = 40.0
CONTEXT_PENALTY = 40.0
CONTEXT_NEAR_PENALTY = 8.0
CONTEXT_NEAR_RATIO = 0.8
BUDGET_PENALTY = 30.0
COST_BONUS_MAX = 10.0
LOCAL_COST_BONUS = 10.0


def score_model(model: ModelSpec, needs: UserNeeds) -> Recommendation:
    """Score one model against the user's needs and explain the result."""
    cost = estimate_cost(model, needs)
    breakdown: dict[str, float] = {}
    pros: list[str] = []
    limits: list[str] = []

    # 1) quality for this task (0..50)
    quality = model.strengths.get(needs.task, 0.5)
    breakdown["quality"] = round(quality * QUALITY_MAX, 2)
    pros.append(f"کیفیت تقریبی برای «{needs.task.value}»: {quality:.0%}")

    # 2) privacy
    privacy_points = 0.0
    if needs.privacy is PrivacyLevel.HIGH:
        if model.kind is ModelKind.LOCAL:
            privacy_points = PRIVACY_HIGH_BONUS
            pros.append("اجرای محلی؛ داده از سازمان خارج نمی‌شود")
        else:
            privacy_points = -PRIVACY_HIGH_PENALTY
            limits.append("ارسال داده به سرویس ابری با حریم خصوصی «high» سازگار نیست")
    elif needs.privacy is PrivacyLevel.MEDIUM and model.kind is ModelKind.LOCAL:
        privacy_points = PRIVACY_MEDIUM_BONUS
        pros.append("اجرای محلی ریسک نشت داده را کم می‌کند")
    breakdown["privacy"] = privacy_points

    # 3) RAM (local only)
    ram_points = 0.0
    if model.kind is ModelKind.LOCAL:
        if needs.ram_gb < model.min_ram_gb:
            ram_points = -RAM_PENALTY
            limits.append(
                f"RAM کافی نیست: نیاز {model.min_ram_gb:g}GB، موجود {needs.ram_gb:g}GB"
            )
        else:
            pros.append(
                f"روی {needs.ram_gb:g}GB RAM اجرا می‌شود (نیاز ≈{model.min_ram_gb:g}GB)"
            )
    breakdown["ram"] = ram_points

    # 4) context window
    context_points = 0.0
    need_ctx = cost.required_context
    if need_ctx > model.context_window:
        context_points = -CONTEXT_PENALTY
        limits.append(
            f"context کافی نیست: نیاز {need_ctx:,} token، ظرفیت {model.context_window:,}"
        )
    elif need_ctx > CONTEXT_NEAR_RATIO * model.context_window:
        context_points = -CONTEXT_NEAR_PENALTY
        limits.append("ورودی به سقف context نزدیک است")
    breakdown["context"] = context_points

    # 5) cost vs budget
    if model.kind is ModelKind.CLOUD:
        if cost.monthly_cost > needs.budget:
            cost_points = -BUDGET_PENALTY
            limits.append(
                f"هزینهٔ ماهانه ({cost.monthly_cost:,.2f}$) از بودجه "
                f"({needs.budget:,.2f}$) بیشتر است"
            )
        else:
            ratio = cost.monthly_cost / needs.budget if needs.budget > 0 else 1.0
            cost_points = COST_BONUS_MAX * (1.0 - ratio)
            pros.append(
                f"هزینهٔ تخمینی {cost.monthly_cost:,.2f}$ داخل بودجه است "
                f"(ورودی {cost.input_cost:,.2f}$ + خروجی {cost.output_cost:,.2f}$)"
            )
    else:
        cost_points = LOCAL_COST_BONUS
        pros.append("بدون هزینهٔ per-token")
        limits.append("هزینهٔ سخت‌افزار، برق و نگهداری جداگانه است")
    breakdown["cost"] = round(cost_points, 2)

    score = max(0.0, min(100.0, sum(breakdown.values())))

    return Recommendation(
        model=model,
        score=round(score, 1),
        monthly_cost=cost.monthly_cost,
        pros=pros,
        limits=limits,
        breakdown=breakdown,
    )


def rank_models(
    needs: UserNeeds,
    catalog: list[ModelSpec] | None = None,
    top: int = 3,
) -> list[Recommendation]:
    """Single entry point for every UI (CLI, API, Streamlit, React)."""
    models = load_catalog() if catalog is None else catalog
    recs = [score_model(m, needs) for m in models]
    recs.sort(key=lambda r: r.score, reverse=True)
    return recs[:top]