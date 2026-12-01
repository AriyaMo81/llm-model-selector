from fastapi import APIRouter

from app.exceptions import AppError
from app.schemas import Recommendation, UserNeeds
from app.services.scoring import rank_models

router = APIRouter(prefix="/api/rank", tags=["rank"])


@router.post("", response_model=list[Recommendation])
def rank(needs: UserNeeds, top: int = 3) -> list[Recommendation]:
    """Rank models for the given needs and return the top-N."""
    if not 1 <= top <= 20:
        raise AppError(400, "top must be between 1 and 20")
    return rank_models(needs, top=top)