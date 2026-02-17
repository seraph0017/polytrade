import asyncio
import logging
from datetime import datetime, timedelta
import random

# Add project root to path
import os
import sys
sys.path.append(os.getcwd())

from strategy.backtest import BacktestEngine
from strategy.market_making import MarketMakingStrategy
from data.models import OrderBookTick
from ops.logger import setup_logger

logger = setup_logger()

def generate_mock_data(token_id: str, count: int = 100) -> list[OrderBookTick]:
    """Generate synthetic random walk data for testing."""
    ticks = []
    price = 0.50
    base_time = datetime.now()
    
    for i in range(count):
        # Random walk
        change = random.uniform(-0.01, 0.01)
        price += change
        price = max(0.01, min(0.99, price)) # Clamp
        
        bid = price - 0.005
        ask = price + 0.005
        
        tick = OrderBookTick(
            market_id="mock_market",
            token_id=token_id,
            timestamp=base_time + timedelta(seconds=i),
            bids=[[bid, 1000.0]],
            asks=[[ask, 1000.0]]
        )
        ticks.append(tick)
        
    return ticks

async def main():
    logger.info("Starting Backtest Demo...")
    
    token_id = "123456789"
    
    # 1. Initialize Strategy
    strategy = MarketMakingStrategy(name="MM_Demo", spread=0.04, size=100.0)
    strategy.target_token_id = token_id
    
    # 2. Initialize Engine
    engine = BacktestEngine(
        strategy=strategy,
        start_time=datetime.now(),
        end_time=datetime.now() + timedelta(hours=1)
    )
    
    # 3. Load Data
    data = generate_mock_data(token_id, count=50)
    engine.load_data(data)
    
    # 4. Run Backtest
    await engine.run()

if __name__ == "__main__":
    asyncio.run(main())
