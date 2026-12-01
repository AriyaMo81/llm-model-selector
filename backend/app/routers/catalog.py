from fastapi import APIRouter

from app.catalog import load_catalog
from app.schemas import ModelSpec

router = APIRouter(prefix="/api/catalog", tags=["catalog"])


@router.get("", response_model=list[ModelSpec])
def get_catalog() -> list[ModelSpec]:
    """Return every model in the catalog."""
    return load_catalog()