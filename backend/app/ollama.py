"""Detect locally installed Ollama models.

This module NEVER raises: every failure becomes a readable warning,
because a missing Ollama must not stop the program.
"""

from __future__ import annotations

import httpx
from pydantic import BaseModel, Field

OLLAMA_BASE_URL = "http://localhost:11434"
TIMEOUT_SECONDS = 2.0


class OllamaStatus(BaseModel):
    """Result of probing the local Ollama endpoint."""

    available: bool
    models: list[str] = Field(default_factory=list)
    message: str


def detect_ollama(
    base_url: str = OLLAMA_BASE_URL,
    timeout: float = TIMEOUT_SECONDS,
) -> OllamaStatus:
    """GET /api/tags and return installed model names, or a readable warning."""
    url = base_url.rstrip("/") + "/api/tags"
    try:
        response = httpx.get(url, timeout=timeout)
        response.raise_for_status()
        payload = response.json()
    except httpx.ConnectError:
        return OllamaStatus(
            available=False,
            message="اتصال به Ollama برقرار نشد؛ آیا سرویس اجرا شده است؟ (ollama serve)",
        )
    except httpx.TimeoutException:
        return OllamaStatus(available=False, message="زمان اتصال به Ollama تمام شد (timeout).")
    except httpx.HTTPStatusError as exc:
        return OllamaStatus(
            available=False,
            message=f"Ollama پاسخ ناموفق داد: HTTP {exc.response.status_code}",
        )
    except httpx.HTTPError as exc:
        return OllamaStatus(available=False, message=f"خطای شبکه در اتصال به Ollama: {exc}")
    except ValueError:
        return OllamaStatus(available=False, message="پاسخ Ollama JSON معتبر نبود.")

    if not isinstance(payload, dict):
        return OllamaStatus(available=False, message="ساختار پاسخ Ollama غیرمنتظره بود.")

    entries = payload.get("models", [])
    if not isinstance(entries, list):
        entries = []
    names = [m["name"] for m in entries if isinstance(m, dict) and m.get("name")]

    return OllamaStatus(
        available=True,
        models=names,
        message=f"Ollama فعال است؛ {len(names)} مدل نصب‌شده پیدا شد.",
    )


def _norm(name: str) -> str:
    return name.strip().lower().removesuffix(":latest")


def is_installed(model_name: str, status: OllamaStatus) -> bool:
    """Match catalog names against Ollama tags (qwen2.5:7b ~ qwen2.5:7b-instruct-q4_K_M)."""
    target = _norm(model_name)
    for raw in status.models:
        name = _norm(raw)
        if name == target:
            return True
        if ":" in target:
            if name.startswith(target):
                return True
        elif name.split(":")[0] == target:
            return True
    return False