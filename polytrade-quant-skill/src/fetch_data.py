import os
import sys
import asyncio
import logging
from typing import List, Dict, Any, Optional

# --- Dynamic Path Setup ---
current_dir = os.path.dirname(os.path.abspath(__file__))
skill_root = os.path.dirname(current_dir)
project_root = os.path.dirname(skill_root) # Assuming polytrade-quant-skill is in project root

if project_root not in sys.path:
    sys.path.append(project_root)

try:
    from execution.account import AccountManager
    from data.gamma import GammaClient
    from config.settings import settings
except ImportError:
    # Fallback for when symlinked
    polymarket_home = os.getenv("POLYMARKET_HOME")
    if polymarket_home and polymarket_home not in sys.path:
        sys.path.append(polymarket_home)
        from execution.account import AccountManager
        from data.gamma import GammaClient
        from config.settings import settings

logger = logging.getLogger("polytrade.skill.fetch_data")

class PolytradeDataFetcher:
    """
    Helper class for the Skill to fetch live data from Polytrade.
    """
    def __init__(self):
        self.gamma = GammaClient()
        self.account = AccountManager()

    async def get_market_data(self, keyword: str = "", limit: int = 10) -> List[Dict[str, Any]]:
        """
        Fetches markets matching a keyword.
        """
        markets = await self.gamma.get_markets(limit=100, active=True)
        results = []
        kw_lower = keyword.lower()

        for m in markets:
            if kw_lower in m.get("question", "").lower():
                results.append({
                    "id": m.get("id"),
                    "question": m.get("question"),
                    "prices": m.get("outcomePrices"),
                    "volume_24h": m.get("volume24hr"),
                    "liquidity": m.get("liquidity")
                })
                if len(results) >= limit:
                    break
        return results

    async def get_user_history(self) -> List[Dict[str, Any]]:
        """
        Fetches user trading history for analysis.
        """
        proxy = await self.account.get_proxy_wallet()
        if not proxy:
            return []
        return await self.account.get_activity(proxy, limit=50)

if __name__ == "__main__":
    fetcher = PolytradeDataFetcher()
    print("Fetching 'Trump' markets...")
    markets = asyncio.run(fetcher.get_market_data("Trump"))
    for m in markets:
        print(f"- {m['question']} (Vol: {m['volume_24h']})")
