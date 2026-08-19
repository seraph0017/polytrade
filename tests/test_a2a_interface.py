from unittest.mock import AsyncMock

import pytest

import a2a_interface


@pytest.fixture
def interface(monkeypatch):
    account_manager = object()
    gamma_client = AsyncMock()
    monkeypatch.setattr(a2a_interface, "AccountManager", lambda: account_manager)
    monkeypatch.setattr(a2a_interface, "GammaClient", lambda: gamma_client)
    return a2a_interface.A2AInterface(), gamma_client


def test_natural_language_analysis_takes_priority_over_generic_market_scan():
    request = a2a_interface.A2ARequest.from_natural_language(
        "分析市场 123456789012345678901"
    )

    assert request.command == "analyze"
    assert request.params["market_id"] == "123456789012345678901"


@pytest.mark.asyncio
async def test_scan_uses_gamma_market_listing(interface):
    client, gamma_client = interface
    gamma_client.get_markets.return_value = []

    result = await client._handle_scan({"strategy": "expiry"})

    gamma_client.get_markets.assert_awaited_once_with(
        limit=20,
        active=True,
        closed=False,
    )
    assert result["data"]["opportunities_found"] == 0


@pytest.mark.asyncio
async def test_analyze_looks_up_market_by_id(interface):
    client, gamma_client = interface
    gamma_client.get_markets.return_value = [
        {
            "question": "Will the test pass?",
            "description": "Regression fixture",
            "volume": "100",
            "liquidity": "50",
            "endDate": "2026-08-31T00:00:00Z",
        }
    ]

    result = await client._handle_analyze({"market_id": "market-123"})

    gamma_client.get_markets.assert_awaited_once_with(
        limit=1,
        active=False,
        closed=False,
        id="market-123",
    )
    assert result["data"]["question"] == "Will the test pass?"
