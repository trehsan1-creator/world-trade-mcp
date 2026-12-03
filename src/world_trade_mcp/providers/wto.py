"""World Trade Organization Timeseries API adapter."""

from __future__ import annotations

import re
from typing import Any

from world_trade_mcp.config import settings
from world_trade_mcp.http import ProviderError, get_json

BASE_URL = "https://api.wto.org/timeseries/v1"


async def get_timeseries(
    *,
    indicator_code: str,
    reporter_code: str,
    periods: str,
    partner_code: str | None = None,
) -> dict[str, Any]:
    """Fetch a WTO time series. A free developer API key is required."""
    api_key = settings.wto_api_key
    if not api_key:
        raise ProviderError(
            "WTO API key is not configured. Create a free key at https://apiportal.wto.org/ "
            "and set WTO_API_KEY in the server environment."
        )
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", indicator_code):
        raise ValueError("Invalid indicator_code.")
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,20}", reporter_code):
        raise ValueError("Invalid reporter_code.")
    if not re.fullmatch(r"[0-9,:-]{4,30}", periods):
        raise ValueError("periods should be a year or range, e.g. 2015-2024.")
    if partner_code and not re.fullmatch(r"[A-Za-z0-9_-]{1,20}", partner_code):
        raise ValueError("Invalid partner_code.")

    params: dict[str, Any] = {
        "i": indicator_code,
        "r": reporter_code,
        "ps": periods,
        "subscription-key": api_key,
    }
    if partner_code:
        params["p"] = partner_code

    payload = await get_json(f"{BASE_URL}/data", params=params)
    return {
        "source": "World Trade Organization (WTO)",
        "query": {
            "indicator_code": indicator_code,
            "reporter_code": reporter_code,
            "partner_code": partner_code,
            "periods": periods,
        },
        "data": payload,
        "documentation": "https://apiportal.wto.org/",
        "notes": [
            "WTO indicator codes and reporter/partner codes must match the provider's metadata.",
            "The API key is sent server-side and is not included in the returned result.",
        ],
    }
