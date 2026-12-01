"""API contract tests via in-process TestClient (no real port)."""

from fastapi.testclient import TestClient

from app.main import create_app

client = TestClient(create_app())


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_catalog_returns_models():
    r = client.get("/api/catalog")
    assert r.status_code == 200
    names = {m["name"] for m in r.json()}
    assert {"qwen2.5:7b", "cloud-small"} <= names


def test_ollama_endpoint_shape():
    r = client.get("/api/ollama")
    assert r.status_code == 200
    data = r.json()
    assert {"available", "models", "message"} <= set(data)


def test_rank_returns_sorted_top_three():
    payload = {
        "task": "coding", "privacy": "high", "ram_gb": 16,
        "requests": 5000, "input_tokens": 1500, "output_tokens": 300,
        "budget": 100,
    }
    r = client.post("/api/rank", json=payload)
    assert r.status_code == 200
    data = r.json()
    assert len(data) == 3
    scores = [d["score"] for d in data]
    assert scores == sorted(scores, reverse=True)
    assert all(d["model"]["kind"] == "local" for d in data)


def test_rank_invalid_task_is_422():
    payload = {
        "task": "invalid", "privacy": "medium", "ram_gb": 16,
        "requests": 1000, "input_tokens": 1000, "output_tokens": 200,
        "budget": 50,
    }
    assert client.post("/api/rank", json=payload).status_code == 422


def test_rank_top_out_of_range_is_400():
    payload = {
        "task": "qa", "privacy": "medium", "ram_gb": 16,
        "requests": 1000, "input_tokens": 1000, "output_tokens": 200,
        "budget": 50,
    }
    r = client.post("/api/rank?top=99", json=payload)
    assert r.status_code == 400
    assert "top" in r.json()["error"]