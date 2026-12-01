"""Ollama detection must never crash the app."""

import httpx

from app.clients.ollama import OllamaStatus, detect_ollama, is_installed


class FakeResponse:
    def __init__(self, payload=None, bad_json=False):
        self._payload = payload
        self._bad_json = bad_json

    def raise_for_status(self):
        return None

    def json(self):
        if self._bad_json:
            raise ValueError("not json")
        return self._payload


def test_detect_ollama_success(monkeypatch):
    payload = {"models": [{"name": "qwen2.5:7b"}, {"name": "llama3.2:3b"}]}
    monkeypatch.setattr(httpx, "get", lambda *a, **k: FakeResponse(payload))

    status = detect_ollama()

    assert status.available is True
    assert status.models == ["qwen2.5:7b", "llama3.2:3b"]


def test_detect_ollama_connection_error(monkeypatch):
    def boom(*a, **k):
        raise httpx.ConnectError("connection refused")

    monkeypatch.setattr(httpx, "get", boom)
    status = detect_ollama()

    assert status.available is False
    assert status.models == []
    assert "Ollama" in status.message


def test_detect_ollama_timeout(monkeypatch):
    def boom(*a, **k):
        raise httpx.ReadTimeout("too slow")

    monkeypatch.setattr(httpx, "get", boom)
    assert detect_ollama().available is False


def test_detect_ollama_invalid_json(monkeypatch):
    monkeypatch.setattr(httpx, "get", lambda *a, **k: FakeResponse(bad_json=True))
    assert detect_ollama().available is False


def test_is_installed_matches_quantized_tags():
    status = OllamaStatus(available=True, models=["qwen2.5:7b-instruct-q4_K_M"], message="ok")
    assert is_installed("qwen2.5:7b", status) is True
    assert is_installed("qwen2.5:14b", status) is False