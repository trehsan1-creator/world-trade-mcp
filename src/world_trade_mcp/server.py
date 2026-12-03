"""MCP entry point exposing official trade-data providers."""

from __future__ import annotations

import logging
import os
from typing import Any

from mcp.server.fastmcp import FastMCP
from uvicorn import run as uvicorn_run

from world_trade_mcp.config import settings
from world_trade_mcp.http import ProviderError
from world_trade_mcp.providers import comtrade, eurostat, wits, world_bank, wto

logger = logging.getLogger(__name__)
mcp = FastMCP(
    "World Trade MCP",
    host="0.0.0.0",
    port=int(os.getenv("PORT", "10000")),
    stateless_http=True,
    json_response=True,
)


@mcp.tool()
async def list_data_sources() -> dict[str, Any]:
    """List supported trade-data providers, coverage, and credential readiness."""
    return {
        "project": "World Trade MCP",
        "version": "0.1.0",
        "providers": [
            {
                "id": "un_comtrade",
                "name": "UN Comtrade",
                "status": "ready",
                "coverage": (
                    "Global merchandise trade; annual and monthly; reporter, "
                    "partner and HS product dimensions."
                ),
                "authentication": (
                    "Optional. Anonymous preview works without a key; a registered "
                    "free API key enables the standard data API."
                ),
                "configured": True,
                "access_mode": (
                    "registered_api"
                    if settings.un_comtrade_api_key
                    else "anonymous_preview"
                ),
                "documentation": "https://comtrade.un.org/en/api-docs",
            },
            {
                "id": "wto",
                "name": "World Trade Organization Timeseries",
                "status": "ready",
                "coverage": (
                    "Merchandise trade, trade in services, tariffs, market "
                    "access and related indicators."
                ),
                "authentication": "Free developer API key required.",
                "configured": bool(settings.wto_api_key),
                "documentation": "https://apiportal.wto.org/",
            },
            {
                "id": "world_bank",
                "name": "World Bank Indicators",
                "status": "ready",
                "coverage": "Trade, GDP and development indicators by country and year.",
                "authentication": "No API key required.",
                "configured": True,
                "documentation": (
                    "https://datahelpdesk.worldbank.org/knowledgebase/articles/889392"
                ),
            },
            {
                "id": "eurostat",
                "name": "Eurostat",
                "status": "ready",
                "coverage": (
                    "EU trade in goods and services and other European "
                    "statistical datasets."
                ),
                "authentication": "No API key required.",
                "configured": True,
                "documentation": "https://ec.europa.eu/eurostat/web/user-guides/data-browser/api-data-access",
            },
            {
                "id": "wits_unctad_trains",
                "name": "World Integrated Trade Solution (WITS) / UNCTAD TRAINS",
                "status": "ready",
                "coverage": (
                    "Trade indicators, aggregate tariff statistics, and "
                    "UNCTAD TRAINS MFN/preferential tariffs."
                ),
                "authentication": "No API key is documented for the public REST endpoints.",
                "configured": True,
                "documentation": "https://wits.worldbank.org/witsapiintro.aspx",
            },
            {
                "id": "itc_trade_map",
                "name": "ITC Trade Map",
                "status": "access_review_required",
                "coverage": (
                    "Trade indicators, time series, product and partner "
                    "breakdowns, and company directory."
                ),
                "authentication": (
                    "ITC states that its secure API is available only in specific "
                    "circumstances; a normal website account does not guarantee API access."
                ),
                "documentation": "https://www.trademap.org/stFAQ.aspx",
                "policy": (
                    "No website scraping or access-control bypass. Add only "
                    "through an authorized API or user-provided export."
                ),
            },
        ],
        "security": {
            "secrets_stored_in_repository": False,
            "secret_configuration": "Environment variables",
            "raw_provider_values_preserved": True,
        },
    }


@mcp.tool()
async def get_un_comtrade_trade_data(
    reporter_code: int,
    period: str,
    flow_code: str,
    partner_code: int = 0,
    cmd_code: str = "TOTAL",
    frequency: str = "A",
    classification_code: str = "HS",
    max_records: int = 500,
) -> dict[str, Any]:
    """Get UN Comtrade records; X means exports, M imports, partner 0 means World."""
    return await comtrade.get_trade_data(
        reporter_code=reporter_code,
        period=period,
        flow_code=flow_code,
        partner_code=partner_code,
        cmd_code=cmd_code,
        frequency=frequency,
        classification_code=classification_code,
        max_records=max_records,
    )


@mcp.tool()
async def get_un_comtrade_releases() -> dict[str, Any]:
    """Get the latest public release notices from UN Comtrade."""
    return await comtrade.get_releases()


@mcp.tool()
async def get_wto_timeseries(
    indicator_code: str,
    reporter_code: str,
    periods: str,
    partner_code: str | None = None,
) -> dict[str, Any]:
    """Get WTO indicator data. A free WTO developer key must be set as WTO_API_KEY."""
    return await wto.get_timeseries(
        indicator_code=indicator_code,
        reporter_code=reporter_code,
        periods=periods,
        partner_code=partner_code,
    )


@mcp.tool()
async def get_wits_trade_stats(
    dataset: str,
    reporter_code: str,
    year: str,
    partner_code: str,
    product_code: str,
    indicator_code: str,
) -> dict[str, Any]:
    """Get WITS Trade Stats trade/tariff indicators; dataset is tradestats-trade or tradestats-tariff."""
    return await wits.get_trade_stats(
        dataset=dataset,
        reporter_code=reporter_code,
        year=year,
        partner_code=partner_code,
        product_code=product_code,
        indicator_code=indicator_code,
    )


@mcp.tool()
async def get_wits_unctad_tariffs(
    reporter_code: str,
    partner_code: str,
    product_code: str,
    year: str,
    data_type: str = "reported",
) -> dict[str, Any]:
    """Get UNCTAD TRAINS HS6 tariff rates via WITS; data_type is reported or aveestimated."""
    return await wits.get_unctad_tariffs(
        reporter_code=reporter_code,
        partner_code=partner_code,
        product_code=product_code,
        year=year,
        data_type=data_type,
    )


@mcp.tool()
async def get_world_bank_indicator(
    country_code: str,
    indicator_code: str,
    date_range: str | None = None,
    per_page: int = 100,
) -> dict[str, Any]:
    """Get a World Bank indicator. Example trade codes: NE.EXP.GNFS.CD and NE.IMP.GNFS.CD."""
    return await world_bank.get_indicator(
        country_code=country_code,
        indicator_code=indicator_code,
        date_range=date_range,
        per_page=per_page,
    )


@mcp.tool()
async def get_eurostat_dataset(
    dataset_code: str,
    filters: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Get a public Eurostat JSON-stat dataset using its dataset code and dimension filters."""
    return await eurostat.get_dataset(dataset_code=dataset_code, filters=filters)


def main() -> None:
    logging.basicConfig(
        level=getattr(logging, settings.log_level, logging.INFO),
        format="%(levelname)s %(name)s: %(message)s",
    )
    transport = os.getenv("MCP_TRANSPORT", "stdio").strip().lower()

    try:
        if transport == "stdio":
            mcp.run()
            return

        if transport == "streamable-http":
            from world_trade_mcp.hosting import BearerTokenAndHealthMiddleware

            token = os.getenv("MCP_AUTH_TOKEN", "").strip()
            if len(token) < 32:
                raise RuntimeError(
                    "MCP_AUTH_TOKEN must be configured with at least 32 characters "
                    "when MCP_TRANSPORT=streamable-http."
                )

            app = mcp.streamable_http_app()
            protected_app = BearerTokenAndHealthMiddleware(app, token)
            port = int(os.getenv("PORT", "10000"))
            logger.info("Starting authenticated Streamable HTTP MCP server on port %s", port)
            uvicorn_run(
                protected_app,
                host="0.0.0.0",
                port=port,
                log_level=settings.log_level.lower(),
                proxy_headers=True,
                forwarded_allow_ips="*",
            )
            return

        raise RuntimeError("MCP_TRANSPORT must be either stdio or streamable-http.")
    except ProviderError as exc:
        logger.error("%s", exc)
        raise


if __name__ == "__main__":
    main()
