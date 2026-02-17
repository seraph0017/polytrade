import aiohttp
import asyncio
import logging
from typing import List, Optional
from pydantic import ValidationError

from config.settings import settings
from data.models import Market
from data.storage import StorageManager

logger = logging.getLogger("polymarket_trade.data.fetcher")

class MarketFetcher:
    def __init__(self, storage: StorageManager):
        self.storage = storage
        self.session: Optional[aiohttp.ClientSession] = None

    async def start(self):
        self.session = aiohttp.ClientSession()

    async def stop(self):
        if self.session:
            await self.session.close()

    async def fetch_markets(self, active_only: bool = True) -> List[Market]:
        """
        Fetch markets from Gamma API.
        """
        url = f"{settings.GAMMA_API_URL}/markets"
        params = {}
        if active_only:
            params["active"] = "true"

        logger.info(f"Fetching markets from {url}...")
        
        try:
            async with self.session.get(url, params=params) as response:
                if response.status != 200:
                    logger.error(f"Failed to fetch markets: {response.status}")
                    return []
                
                data = await response.json()
                
                markets = []
                for item in data:
                    try:
                        market = Market(**item)
                        markets.append(market)
                    except ValidationError as e:
                        logger.warning(f"Skipping invalid market data: {e}")
                        continue
                
                logger.info(f"Fetched {len(markets)} markets")
                
                # Save to DB
                self.storage.save_markets(markets)
                
                return markets

        except Exception as e:
            logger.error(f"Error fetching markets: {e}")
            return []

    async def run_daemon(self, interval_seconds: int = 60):
        """
        Continuously fetch markets at a given interval.
        """
        await self.start()
        while True:
            await self.fetch_markets()
            await asyncio.sleep(interval_seconds)
