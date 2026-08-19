import pytest
import asyncio
from unittest.mock import MagicMock, AsyncMock
from datetime import datetime

from data.models import Market, OrderBookTick
from data.fetcher import MarketFetcher
from data.stream import OrderBookStream
from data.storage import StorageManager

@pytest.fixture
def mock_storage():
    storage = MagicMock(spec=StorageManager)
    storage.save_markets = MagicMock()
    storage.save_tick = MagicMock()
    return storage

@pytest.mark.asyncio
async def test_fetcher_fetch_markets(mock_storage):
    # Mock response data
    mock_market_data = [{
        "id": "1",
        "question": "Test Market",
        "conditionId": "0x123",
        "slug": "test-market",
        "active": True,
        "closed": False,
        "outcomes": ["Yes", "No"],
        "clobTokenIds": ["1", "2"]
    }]

    fetcher = MarketFetcher(mock_storage)
    
    # Mock aiohttp session
    mock_response = AsyncMock()
    mock_response.status = 200
    mock_response.json.return_value = mock_market_data
    
    mock_session = MagicMock()
    mock_session.get.return_value.__aenter__.return_value = mock_response
    
    fetcher.session = mock_session
    
    markets = await fetcher.fetch_markets()
    
    assert len(markets) == 1
    assert markets[0].id == "1"
    assert markets[0].question == "Test Market"
    mock_storage.save_markets.assert_called_once()

@pytest.mark.asyncio
async def test_stream_handle_message(mock_storage):
    stream = OrderBookStream(mock_storage)
    
    message = """
    [
        {
            "asset_id": "123",
            "bids": [{"price": "0.5", "size": "100"}],
            "asks": [{"price": "0.6", "size": "100"}],
            "timestamp": "1609459200000"
        }
    ]
    """
    
    await stream._handle_message(message)
    
    mock_storage.save_tick.assert_called_once()
    call_args = mock_storage.save_tick.call_args[0][0]
    assert isinstance(call_args, OrderBookTick)
    assert call_args.token_id == "123"
    assert call_args.bids[0] == [0.5, 100.0]
