"""Eurostat public Statistics API adapter."""

from __future__ import annotations

import re
from typing import Any

from world_trade_mcp.http import get_json

BASE_URL = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data"


async def get_dataset(
    *,
    dataset_code: str,
    filters: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Fetch a public Eurostat dataset with optional dimension filters."""
    if not re.fullmatch(r"[A-Za-z0-9_-]{2,100}", dataset_code):
        raise ValueError("Invalid Eurostat dataset_code.")
    params: dict[str, Any] = {"lang": "en", "format": "JSON"}
    for key, value in (filters or {}).items():
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,60}", key):
            raise ValueError(f"Invalid Eurostat filter name: {key}")
        if not isinstance(value, str) or len(value) > 500:
            raise ValueError(f"Invalid value for Eurostat filter: {key}")
        params[key] = value

    payload = await get_json(f"{BASE_URL}/{dataset_code}", params=params)
    return {
        "source": "Eurostat",
        "dataset_code": dataset_code,
        "filters": filters or {},
        "data": payload,
        "documentation": "https://ec.europa.eu/eurostat/web/user-guides/data-browser/api-data-access",
        "notes": [
            (
                "Eurostat returns JSON-stat data; dimension labels and category "
                "indexes are part of the response."
            ),
            (
                "Use the dataset metadata to verify dimension names and allowed "
                "codes before building complex filters."
            ),
        ],
    }
