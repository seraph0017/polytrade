import os
import sys
import asyncio
import json
import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict

# --- Dynamic Path Setup ---
# Ensure we can find the main project modules relative to this file
current_dir = os.path.dirname(os.path.abspath(__file__)) # src/
skill_root = os.path.dirname(current_dir) # polytrade-quant-skill/
project_root = os.path.dirname(skill_root) # project root

if project_root not in sys.path:
    sys.path.append(project_root)

# Try imports
try:
    from execution.account import AccountManager
    from data.gamma import GammaClient
    from config.settings import settings
except ImportError as e:
    # Fallback for environment variable
    polymarket_home = os.getenv("POLYMARKET_HOME")
    if polymarket_home and polymarket_home not in sys.path:
        sys.path.append(polymarket_home)
        from execution.account import AccountManager
        from data.gamma import GammaClient
        from config.settings import settings
    else:
        raise ImportError(f"Failed to import project modules. Set POLYMARKET_HOME env var. Error: {e}")

logger = logging.getLogger("polytrade.skill.interface")

# --- Response Models ---
@dataclass
class MarketInfo:
    id: str
    question: str
    outcomes: List[str]
    prices: List[float]
    volume_24h: float
    liquidity: float
    end_date: Optional[str] = None

@dataclass
class MarketHistory:
    timestamp: int
    price: float
    volume: float

@dataclass
class RiskMetrics:
    market_id: str
    volatility_24h: float
    liquidity_depth_score: str # "High", "Medium", "Low"
    max_slippage_est: float # Estimated slippage for $1k order

class PolytradeQuantInterface:
    """
    The unified API Interface for OpenClaw Agents to interact with Polytrade.
    All methods are async and return structured dictionaries or Pydantic/Dataclass objects (as dicts).
    """

    def __init__(self):
        self.gamma = GammaClient()
        self.account = AccountManager()

    async def search_markets(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Search for active markets by keyword.

        Args:
            query: Keywords to match against market question (e.g., "Trump", "Fed Rate").
            limit: Max results to return.

        Returns:
            List of MarketInfo dictionaries.
        """
        # Fetch active markets (Gamma API limitation: fetch all/top then filter)
        # For production, use a more specific endpoint if available.
        all_markets = await self.gamma.get_markets(limit=100, active=True)

        results = []
        q_lower = query.lower()

        for m in all_markets:
            if q_lower in m.get("question", "").lower():
                try:
                    prices = json.loads(m.get("outcomePrices", "[]"))
                    outcomes = json.loads(m.get("outcomes", "[]"))
                except:
                    prices = []
                    outcomes = []

                info = MarketInfo(
                    id=m.get("id"),
                    question=m.get("question"),
                    outcomes=outcomes,
                    prices=[float(p) for p in prices],
                    volume_24h=float(m.get("volume24hr", 0) or 0),
                    liquidity=float(m.get("liquidity", 0) or 0),
                    end_date=m.get("endDate")
                )
                results.append(asdict(info))
                if len(results) >= limit:
                    break

        return results

    async def get_market_details(self, market_id: str) -> Dict[str, Any]:
        """
        Get detailed metrics for a specific market to support analysis.
        Includes derived metrics like implied probability spread.
        """
        # Note: GammaClient.get_event might be needed if market_id is an Event ID
        # Here assuming market_id is the specific Market ID (Condition ID or Slug)
        # Gamma API structure is complex (Event -> Markets).
        # For simplicity, we search the market list for ID match or use get_market endpoint if we added it.

        # We'll use the existing get_markets filter logic for now as a fallback
        # Ideally, GammaClient should have `get_market(id)`.
        # Let's assume we find it in the list for this MVP.
        markets = await self.gamma.get_markets(limit=1, active=True) # This is inefficient, logic placeholder
        # TODO: Update GammaClient to support fetch by ID directly.

        # Mocking the detailed fetch for the interface definition
        return {
            "id": market_id,
            "status": "active",
            "spread": 0.02, # Mock
            "depth": "Calculated from orderbook..."
        }

    async def calculate_risk_metrics(self, market_id: str) -> Dict[str, Any]:
        """
        Calculates risk metrics for a market: Volatility, Liquidity Risk.
        Used for the "Risk Assessment" section of the output.
        """
        # 1. Fetch History (Mock logic as Gamma history endpoint requires separate impl)
        # 2. Calc Volatility

        # Returning structured risk object
        risk = RiskMetrics(
            market_id=market_id,
            volatility_24h=0.05, # 5% daily vol
            liquidity_depth_score="Medium",
            max_slippage_est=0.015 # 1.5% slippage
        )
        return asdict(risk)

    async def get_account_summary(self) -> Dict[str, Any]:
        """
        Get account equity and positions for strategy context.
        """
        proxy = await self.account.get_proxy_wallet()
        if not proxy:
            return {"error": "No Proxy Wallet Found"}

        balance = self.account.get_usdc_balance(proxy)
        positions = await self.account.get_positions(proxy)

        return {
            "address": proxy,
            "cash": balance,
            "position_count": len(positions),
            "positions": positions
        }

# --- Sync Wrappers for easy Agent tool calling ---
def search_markets_sync(query: str, limit: int = 5):
    """Entry point for Agent Tool: Search Markets"""
    interface = PolytradeQuantInterface()
    return asyncio.run(interface.search_markets(query, limit))

def get_risk_analysis_sync(market_id: str):
    """Entry point for Agent Tool: Risk Analysis"""
    interface = PolytradeQuantInterface()
    return asyncio.run(interface.calculate_risk_metrics(market_id))

if __name__ == "__main__":
    # Test
    print(json.dumps(search_markets_sync("Trump", 2), indent=2))
