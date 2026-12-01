from fastapi import APIRouter

from app.clients.ollama import OllamaStatus, detect_ollama

router = APIRouter(prefix="/api/ollama", tags=["ollama"])


@router.get("", response_model=OllamaStatus)
def get_ollama() -> OllamaStatus:
    """Probe the local Ollama endpoint. Never raises."""
    return detect_ollama()