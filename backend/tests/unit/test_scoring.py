"""The project's acceptance criteria, executable."""

import pytest

from app.catalog import load_catalog
from app.schemas import ModelKind, ModelSpec, PrivacyLevel, TaskType, UserNeeds
from app.services.pricing import estimate_cost
from app.services.scoring import RAM_PENALTY, rank_models, score_model


def make_model(**overrides) -> ModelSpec:
    data = dict(
        name="test-model", kind=ModelKind.CLOUD, context_window=128_000,
        min_ram_gb=0, price_in=1.0, price_out=2.0,
        strengths={t: 0.8 for t in TaskType},
    )
    data.update(overrides)
    return ModelSpec(**data)


def make_needs(**overrides) -> UserNeeds:
    data = dict(
        task=TaskType.CODING, privacy=PrivacyLevel.HIGH, ram_gb=16,
        requests=5_000, input_tokens=1_500, output_tokens=300, budget=100,
    )
    data.update(overrides)
    return UserNeeds(**data)


def test_cost_is_sum_of_input_and_output():
    model = make_model(price_in=2.0, price_out=10.0)
    needs = make_needs(requests=1_000, input_tokens=1_000, output_tokens=500)
    cost = estimate_cost(model, needs)
    assert cost.input_tokens == 1_000_000
    assert cost.output_tokens == 500_000
    assert cost.monthly_cost == pytest.approx(7.0)


def test_local_model_has_no_per_token_cost():
    model = make_model(kind=ModelKind.LOCAL, min_ram_gb=8, price_in=0, price_out=0)
    assert estimate_cost(model, make_needs()).monthly_cost == 0


def test_high_privacy_ranks_local_above_cloud():
    strengths = make_model().strengths
    local = make_model(kind=ModelKind.LOCAL, min_ram_gb=8, price_in=0, price_out=0,
                       strengths=strengths)
    cloud = make_model(kind=ModelKind.CLOUD, strengths=strengths)
    needs = make_needs(privacy=PrivacyLevel.HIGH, ram_gb=16)
    assert score_model(local, needs).score > score_model(cloud, needs).score


def test_insufficient_ram_penalizes_and_explains():
    model = make_model(kind=ModelKind.LOCAL, min_ram_gb=48, price_in=0, price_out=0)
    tight = score_model(model, make_needs(ram_gb=16))
    roomy = score_model(model, make_needs(ram_gb=64))
    assert tight.score == pytest.approx(roomy.score - RAM_PENALTY)
    assert any("RAM کافی نیست" in x for x in tight.limits)


def test_insufficient_context_penalizes():
    model = make_model(context_window=1_000)
    rec = score_model(model, make_needs(input_tokens=1_500, output_tokens=300))
    assert rec.breakdown["context"] == -40.0
    assert any("context" in x for x in rec.limits)


def test_cloud_over_budget_penalizes():
    model = make_model(price_in=3.0, price_out=15.0)
    needs = make_needs(requests=100_000, budget=10, privacy=PrivacyLevel.LOW)
    rec = score_model(model, needs)
    assert rec.monthly_cost > needs.budget
    assert rec.breakdown["cost"] == -30.0


def test_rank_models_returns_sorted_top_three():
    recs = rank_models(make_needs(), top=3)
    assert len(recs) == 3
    assert [r.score for r in recs] == sorted([r.score for r in recs], reverse=True)
    assert all(r.model.kind is ModelKind.LOCAL for r in recs)


def test_catalog_file_loads():
    catalog = load_catalog()
    assert len(catalog) >= 5
    assert {"qwen2.5:7b", "cloud-small"} <= {m.name for m in catalog}