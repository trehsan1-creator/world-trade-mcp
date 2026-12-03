"""World Integrated Trade Solution (WITS) API adapter."""

from __future__ import annotations

import re
from typing import Any
from urllib.parse import quote

from world_trade_mcp.http import get_json

BASE_URL = "https://wits.worldbank.org/API/V1/SDMX/V21"


def _validate_segment(value: str, name: str, pattern: str) -> None:
    if not re.fullmatch(pattern, value):
        raise ValueError(f"Invalid WITS {name}.")


async def get_trade_stats(
    *,
    dataset: str,
    reporter_code: str,
    year: str,
    partner_code: str,
    product_code: str,
    indicator_code: str,
) -> dict[str, Any]:
    """Fetch WITS Trade Stats trade or tariff indicator data."""
    if dataset not in {"tradestats-trade", "tradestats-tariff"}:
        raise ValueError("dataset must be tradestats-trade or tradestats-tariff.")
    _validate_segment(reporter_code, "reporter_code", r"[A-Za-z0-9;_-]{2,100}")
    _validate_segment(partner_code, "partner_code", r"[A-Za-z0-9;_-]{2,100}")
    _validate_segment(product_code, "product_code", r"[A-Za-z0-9;_.-]{1,100}")
    _validate_segment(indicator_code, "indicator_code", r"[A-Za-z0-9;_-]{1,100}")
    _validate_segment(year, "year", r"(?:all|\d{4}(?:;\d{4})*)")
    if reporter_code.lower() == "all" and partner_code.lower() == "all":
        raise ValueError("WITS does not allow both reporter and partner to be ALL.")

    parts = (
        dataset,
        "reporter",
        reporter_code,
        "year",
        year,
        "partner",
        partner_code,
        "product",
        product_code,
        "indicator",
        indicator_code,
    )
    path = "/".join(quote(part, safe=";_.-") for part in parts)
    url = f"{BASE_URL}/datasource/{path}"
    payload = await get_json(url, params={"format": "JSON"})
    return {
        "source": "World Bank WITS Trade Stats",
        "dataset": dataset,
        "query": {
            "reporter_code": reporter_code,
            "year": year,
            "partner_code": partner_code,
            "product_code": product_code,
            "indicator_code": indicator_code,
        },
        "data": payload,
        "documentation": "https://wits.worldbank.org/witsapiintro.aspx",
        "api_guide": "https://wits.worldbank.org/data/public/WITSAPI_UserGuide.pdf",
        "notes": [
            "WITS product codes may be product groups rather than raw HS codes.",
            "Check indicator metadata for the exact meaning, unit, valuation, and periodicity.",
            "Avoid unbounded ALL queries; WITS rejects overly broad requests.",
        ],
    }


async def get_unctad_tariffs(
    *,
    reporter_code: str,
    partner_code: str,
    product_code: str,
    year: str,
    data_type: str = "reported",
) -> dict[str, Any]:
    """Fetch UNCTAD TRAINS MFN or preferential tariff data through WITS."""
    _validate_segment(reporter_code, "reporter_code", r"[A-Za-z0-9;_-]{2,100}")
    _validate_segment(partner_code, "partner_code", r"[A-Za-z0-9;_-]{2,100}")
    _validate_segment(product_code, "product_code", r"[0-9;]{6,100}")
    _validate_segment(year, "year", r"(?:all|\d{4}(?:;\d{4})*)")
    if data_type not in {"reported", "aveestimated"}:
        raise ValueError("data_type must be reported or aveestimated.")

    parts = (
        "datasource",
        "TRN",
        "reporter",
        reporter_code,
        "partner",
        partner_code,
        "product",
        product_code,
        "year",
        year,
        "datatype",
        data_type,
    )
    path = "/".join(quote(part, safe=";_.-") for part in parts)
    url = f"{BASE_URL}/{path}"
    payload = await get_json(url, params={"format": "JSON"})
    return {
        "source": "WITS / UNCTAD TRAINS",
        "query": {
            "reporter_code": reporter_code,
            "partner_code": partner_code,
            "product_code": product_code,
            "year": year,
            "data_type": data_type,
        },
        "data": payload,
        "documentation": "https://wits.worldbank.org/witsapiintro.aspx",
        "api_guide": "https://wits.worldbank.org/data/public/WITSAPI_UserGuide.pdf",
        "notes": [
            "TRAINS provides MFN and preferential tariff information at HS 6-digit level.",
            "aveestimated may include estimated ad-valorem equivalents for specific duties.",
            "Confirm nomenclature and partner eligibility before interpreting a tariff rate.",
        ],
    }
