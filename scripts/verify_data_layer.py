import asyncio
import logging
import sys
from unittest.mock import MagicMock

# Add project root to path
import os
sys.path.append(os.getcwd())

from data.fetcher import MarketFetcher
from data.stream import OrderBookStream
from data.storage import StorageManager
from ops.logger import setup_logger

logger = setup_logger()

async def main():
    logger.info("Starting Data Layer Verification Script...")
    
    # Mock Storage to avoid needing actual DBs running
    mock_storage = MagicMock(spec=StorageManager)
    mock_storage.save_markets = MagicMock(side_effect=lambda x: logger.info(f"Mock Save Markets: {len(x)} items"))
    mock_storage.save_tick = MagicMock(side_effect=lambda x: logger.info(f"Mock Save Tick: {x.token_id}"))

    # 1. Test Market Fetcher
    logger.info("--- Testing Market Fetcher ---")
    fetcher = MarketFetcher(mock_storage)
    await fetcher.start()
    markets = await fetcher.fetch_markets()
    await fetcher.stop()
    
    if markets:
        logger.info(f"Successfully fetched {len(markets)} markets.")
        logger.info(f"Sample Market: {markets[0].question} (ID: {markets[0].id})")
    else:
        logger.error("Failed to fetch markets.")

    # 2. Test OrderBook Stream (Short duration)
    logger.info("--- Testing OrderBook Stream ---")
    stream = OrderBookStream(mock_storage)
    
    # We need some asset IDs to subscribe to. Use fetched markets if available.
    if markets:
        # Get a few token IDs from the first market
        token_ids = []
        for m in markets[:1]: # Just first market
            if m.clob_token_ids:
                token_ids.extend(m.clob_token_ids)
        
        if token_ids:
            logger.info(f"Subscribing to tokens: {token_ids}")
            
            # Run stream for 5 seconds
            task = asyncio.create_task(stream.run())
            
            # Wait for connection then subscribe
            await asyncio.sleep(2)
            await stream.subscribe(token_ids)
            
            logger.info("Listening for 5 seconds...")
            await asyncio.sleep(5)
            
            # Stop (cancel task)
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass
            logger.info("Stream test finished.")
        else:
            logger.warning("No token IDs found to subscribe.")
    else:
        logger.warning("Skipping stream test due to no markets.")

if __name__ == "__main__":
    asyncio.run(main())
