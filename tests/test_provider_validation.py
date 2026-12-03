import pytest

from world_trade_mcp.providers.comtrade import _validate_period, get_trade_data


def test_comtrade_accepts_annual_period() -> None:
    _validate_period("2024", "A")


def test_comtrade_accepts_monthly_period() -> None:
    _validate_period("202401", "M")


@pytest.mark.parametrize(
    ("period", "frequency"),
    [
        ("24", "A"),
        ("202401", "A"),
        ("2024", "M"),
        ("202413", "M"),
        ("20240101", "M"),
        ("2024", "Q"),
    ],
)
def test_comtrade_rejects_invalid_periods(period: str, frequency: str) -> None:
    with pytest.raises(ValueError):
        _validate_period(period, frequency)


@pytest.mark.asyncio
async def test_comtrade_rejects_unsupported_flow_before_network() -> None:
    with pytest.raises(ValueError, match="flow_code"):
        await get_trade_data(
            reporter_code=156,
            period="2024",
            flow_code="IMPORT",
        )


@pytest.mark.asyncio
async def test_comtrade_rejects_negative_country_code_before_network() -> None:
    with pytest.raises(ValueError, match="non-negative"):
        await get_trade_data(
            reporter_code=-1,
            period="2024",
            flow_code="X",
        )
