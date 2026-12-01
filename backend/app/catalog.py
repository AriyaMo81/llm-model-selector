"""Loads and validates the model catalog from a JSON file."""

from __future__ import annotations

import json
from pathlib import Path

from app.schemas import ModelSpec

CATALOG_PATH = Path(__file__).parent.parent / "data" / "catalog.json"

def load_catalog(path: Path = CATALOG_PATH) -> list[ModelSpec]:
    """Read the catalog file and return validated model specs.

    Raises:
        FileNotFoundError: if the catalog file does not exist.
        pydantic.ValidationError: if an entry has invalid fields.
    """
    with path.open(encoding="utf-8") as f:
        raw = json.load(f)
    return [ModelSpec.model_validate(item) for item in raw]