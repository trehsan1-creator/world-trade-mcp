"""UN Comtrade API adapter."""

from __future__ import annotations

import re
from typing import Any

from world_trade_mcp.config import settings
from world_trade_mcp.http import get_json

BASE_URL = "https://comtradeapi.un.org"


def _validate_period(period: str, frequency: str) -> None:
    if frequency == "A" and not re.fullmatch(r"\d{4}", period):
        raise ValueError("Annual period must be YYYY, for example 2024.")
    if frequency == "M":
        if not re.fullmatch(r"\d{6}", period):
            raise ValueError("Monthly period must be YYYYMM, for example 202401.")
        month = int(period[4:6])
        if month < 1 or month > 12:
            raise ValueError("Monthly period must contain a valid month from 01 to 12.")
    if frequency not in {"A", "M"}:
        raise ValueError("frequency must be A (annual) or M (monthly).")


async def get_trade_data(
    *,
    reporter_code: int,
    period: str,
    flow_code: str,
    partner_code: int = 0,
    cmd_code: str = "TOTAL",
    frequency: str = "A",
    classification_code: str = "HS",
    max_records: int = 500,
) -> dict[str, Any]:
    """Fetch merchandise trade data, using preview or registered API as configured."""
    _validate_period(period, frequency)
    if flow_code not in {"X", "M"}:
        raise ValueError("flow_code must be X (exports) or M (imports).")
    if reporter_code < 0 or partner_code < 0:
        raise ValueError("Country codes must be non-negative integers.")
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,12}", classification_code):
        raise ValueError("Invalid classification_code.")
    if not re.fullmatch(r"[A-Za-z0-9.]{1,20}", cmd_code):
        raise ValueError("Invalid cmd_code.")

    has_key = bool(settings.un_comtrade_api_key)
    if has_key:
        url = f"{BASE_URL}/data/v1/get/C/{frequency}/{classification_code}"
        limit = min(max(int(max_records), 1), 100_000)
        headers = {"Ocp-Apim-Subscription-Key": settings.un_comtrade_api_key or ""}
        access = "registered_api"
    else:
        url = f"{BASE_URL}/public/v1/preview/C/{frequency}/{classification_code}"
        limit = min(max(int(max_records), 1), 500)
        headers = {}
        access = "anonymous_preview"

    params = {
        "reporterCode": reporter_code,
        "partnerCode": partner_code,
        "period": period,
        "cmdCode": cmd_code,
        "flowCode": flow_code,
        "maxRecords": limit,
        "includeDesc": "true",
    }
    payload = await get_json(url, params=params, headers=headers)
    rows = payload.get("data", []) if isinstance(payload, dict) else []
    return {
        "source": "UN Comtrade",
        "access_mode": access,
        "query": {
            "reporter_code": reporter_code,
            "partner_code": partner_code,
            "period": period,
            "flow_code": flow_code,
            "cmd_code": cmd_code,
            "frequency": frequency,
            "classification_code": classification_code,
            "max_records": limit,
        },
        "count": payload.get("count", len(rows)) if isinstance(payload, dict) else len(rows),
        "returned_records": len(rows),
        "records": rows,
        "notes": [
            "Anonymous preview is limited to 500 records per request.",
            (
                "A registered free API key enables the standard data API; "
                "daily quotas and fair-use limits apply."
            ),
            (
                "Values and quantities should be interpreted using the original "
                "Comtrade fields and classification."
            ),
        ] if not has_key else [
            (
                "Registered API access is being used. Account quotas and "
                "fair-use limits still apply."
            ),
            (
                "Values and quantities should be interpreted using the original "
                "Comtrade fields and classification."
            ),
        ],
        "documentation": "https://comtrade.un.org/en/api-docs",
    }


async def get_releases() -> dict[str, Any]:
    """Return recent public UN Comtrade release notices."""
    url = f"{BASE_URL}/public/v1/getComtradeReleases"
    payload = await get_json(url)
    return {
        "source": "UN Comtrade",
        "releases": payload,
        "documentation": "https://comtrade.un.org/en/api-docs",
    }
