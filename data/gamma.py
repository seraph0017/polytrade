import aiohttp
import logging
from typing import List, Dict, Any, Optional
from config.settings import settings

logger = logging.getLogger("polymarket_trade.data.gamma")

class GammaClient:
    """
    Client for Polymarket Gamma API (Market Data).
    """
    def __init__(self):
        self.base_url = settings.GAMMA_API_URL

    async def get_markets(self,
                          limit: int = 20,
                          offset: int = 0,
                          active: bool = True,
                          closed: bool = False,
                          order: str = "volume24hr", # volume24hr, liquidity, etc.
                          ascending: bool = False,
                          **kwargs) -> List[Dict[str, Any]]:
        """
        Fetches a list of markets with filtering and sorting.
        Supports additional filters via kwargs (e.g., token_id, clob_token_id).
        """
        url = f"{self.base_url}/markets"
        params = {
            "limit": limit,
            "offset": offset,
            "active": str(active).lower(),
            "closed": str(closed).lower(),
            "order": order,
            "ascending": str(ascending).lower()
        }

        # Merge kwargs into params
        # Convert keys like 'token_id' to API expected 'token_id' or 'clob_token_id'
        # Actually Gamma API uses 'clob_token_id' or 'token_id' directly?
        # The API docs usually mention 'clob_token_id' for specific token lookup.
        # But let's just pass kwargs through.
        params.update(kwargs)

        try:
            proxy = settings.HTTP_PROXY or settings.HTTPS_PROXY
            async with aiohttp.ClientSession(trust_env=True) as session:
                async with session.get(url, params=params, proxy=proxy) as response:
                    if response.status == 200:
                        data = await response.json()
                        return data if isinstance(data, list) else []
                    else:
                        logger.error(f"Failed to fetch markets: {response.status}")
                        return []
        except Exception as e:
            logger.error(f"Error fetching markets: {e}")
            return []

    async def get_event(self, event_id: str) -> Optional[Dict[str, Any]]:
        """
        Fetches details for a specific event.
        """
        url = f"{self.base_url}/events/{event_id}"
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        return await response.json()
                    return None
        except Exception as e:
            logger.error(f"Error fetching event {event_id}: {e}")
            return None
