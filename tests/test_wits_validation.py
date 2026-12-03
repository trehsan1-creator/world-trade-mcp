import pytest

from world_trade_mcp.providers.wits import get_trade_stats, get_unctad_tariffs


@pytest.mark.asyncio
async def test_wits_rejects_unbounded_reporter_partner_query() -> None:
    with pytest.raises(ValueError, match="both reporter and partner"):
        await get_trade_stats(
            dataset="tradestats-trade",
            reporter_code="all",
            year="2020",
            partner_code="all",
            product_code="fuels",
            indicator_code="XPRT-TRD-VL",
        )


@pytest.mark.asyncio
async def test_wits_rejects_unknown_dataset() -> None:
    with pytest.raises(ValueError, match="dataset"):
        await get_trade_stats(
            dataset="unknown",
            reporter_code="usa",
            year="2020",
            partner_code="wld",
            product_code="fuels",
            indicator_code="XPRT-TRD-VL",
        )


@pytest.mark.asyncio
async def test_wits_rejects_invalid_hs_product_code() -> None:
    with pytest.raises(ValueError, match="product_code"):
        await get_unctad_tariffs(
            reporter_code="840",
            partner_code="000",
            product_code="0901",
            year="2022",
        )


@pytest.mark.asyncio
async def test_wits_rejects_invalid_tariff_data_type() -> None:
    with pytest.raises(ValueError, match="data_type"):
        await get_unctad_tariffs(
            reporter_code="840",
            partner_code="000",
            product_code="090121",
            year="2022",
            data_type="estimated",
        )
