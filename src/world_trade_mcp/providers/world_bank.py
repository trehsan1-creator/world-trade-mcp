"""World Bank Indicators API adapter."""

from __future__ import annotations

import re
from typing import Any
from urllib.parse import quote

from world_trade_mcp.http import get_json

BASE_URL = "https://api.worldbank.org/v2"


async def get_indicator(
    *,
    country_code: str,
    indicator_code: str,
    date_range: str | None = None,
    per_page: int = 100,
) -> dict[str, Any]:
    """Fetch a World Bank indicator for one or more country codes."""
    if not re.fullmatch(r"[A-Za-z0-9;_-]{2,100}", country_code):
        raise ValueError(
            "country_code must be an ISO3 code, 'all', "
            "or a semicolon-separated list."
        )
    if not re.fullmatch(r"[A-Za-z0-9._-]{2,80}", indicator_code):
        raise ValueError("Invalid World Bank indicator code.")
    if date_range and not re.fullmatch(r"\d{4}(:\d{4})?", date_range):
        raise ValueError("date_range must be YYYY or YYYY:YYYY.")
    limit = min(max(int(per_page), 1), 1000)

    url = (
        f"{BASE_URL}/country/{quote(country_code, safe=';')}"
        f"/indicator/{quote(indicator_code, safe='.')}"
    )
    params: dict[str, Any] = {"format": "json", "per_page": limit}
    if date_range:
        params["date"] = date_range

    payload = await get_json(url, params=params)
    metadata = payload[0] if isinstance(payload, list) and payload else {}
    records = payload[1] if isinstance(payload, list) and len(payload) > 1 else []
    return {
        "source": "World Bank Indicators",
        "query": {
            "country_code": country_code,
            "indicator_code": indicator_code,
            "date_range": date_range,
            "per_page": limit,
        },
        "metadata": metadata,
        "records": records,
        "returned_records": len(records) if isinstance(records, list) else 0,
        "documentation": "https://datahelpdesk.worldbank.org/knowledgebase/articles/889392",
        "notes": [
            (
                "World Bank indicator data is not a substitute for detailed "
                "customs-level trade records."
            ),
            (
                "Check the indicator definition, unit, source, and observation "
                "date before comparing values."
            ),
        ],
    }
