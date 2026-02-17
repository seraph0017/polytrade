import pandas as pd
import logging
from typing import List, Dict
from datetime import datetime

from strategy.base import StrategyBase
from data.models import OrderBookTick

logger = logging.getLogger("polymarket_trade.strategy.backtest")

class BacktestEngine:
    """
    Simulates market environment for strategy testing.
    Intercepts strategy orders and matches them against historical data.
    """
    def __init__(self, strategy: StrategyBase, start_time: datetime, end_time: datetime):
        self.strategy = strategy
        self.start_time = start_time
        self.end_time = end_time
        self.data_feed: List[OrderBookTick] = []
        
        # Mocking the client inside strategy
        self.strategy.client = self 
        
        # Backtest State
        self.balance = 10000.0 # Initial USDC
        self.positions: Dict[str, float] = {} # tokenId -> amount
        self.orders: Dict[str, Dict] = {} # orderId -> order
        self.trades: List[Dict] = []
        self._order_id_counter = 0

    def load_data(self, ticks: List[OrderBookTick]):
        """Load historical data for backtest."""
        self.data_feed = sorted(ticks, key=lambda x: x.timestamp)
        logger.info(f"Loaded {len(self.data_feed)} ticks for backtest.")

    async def run(self):
        """Run the backtest simulation."""
        logger.info("Starting Backtest...")
        await self.strategy.on_start()

        for tick in self.data_feed:
            # 1. Update Strategy with new market data
            await self.strategy.on_tick(tick)
            
            # 2. Match Orders
            self._match_orders(tick)

        await self.strategy.on_stop()
        self._generate_report()

    def _match_orders(self, tick: OrderBookTick):
        """
        Simple matching logic:
        - Buy Limit: matches if Ask Price <= Limit Price
        - Sell Limit: matches if Bid Price >= Limit Price
        """
        # Get best prices from tick
        best_bid = tick.bids[0][0] if tick.bids else 0.0
        best_ask = tick.asks[0][0] if tick.asks else float('inf')

        for order_id, order in list(self.orders.items()):
            if order["tokenId"] != tick.token_id:
                continue

            executed = False
            price = order["price"]
            size = order["size"]

            if order["side"] == "BUY":
                if best_ask <= price:
                    # Executed at best ask (simulating taker if crossing, or maker getting hit)
                    # For limit order, we assume we get filled at our limit price if market crosses it
                    # Or more realistically, at the market price if it's better? 
                    # Let's assume standard limit fill at limit price for simplicity.
                    executed = True
                    cost = size * price
                    self.balance -= cost
                    self.positions[tick.token_id] = self.positions.get(tick.token_id, 0) + size
            
            elif order["side"] == "SELL":
                if best_bid >= price:
                    executed = True
                    revenue = size * price
                    self.balance += revenue
                    self.positions[tick.token_id] = self.positions.get(tick.token_id, 0) - size

            if executed:
                logger.info(f"Order {order_id} filled: {order['side']} {size} @ {price}")
                self.trades.append({
                    "timestamp": tick.timestamp,
                    "order_id": order_id,
                    "side": order["side"],
                    "price": price,
                    "size": size
                })
                del self.orders[order_id]
                # Notify strategy (optional)
                if order_id in self.strategy.active_orders:
                    del self.strategy.active_orders[order_id]

    # --- Mock Client Interface ---
    async def create_order(self, params: Dict) -> Dict:
        self._order_id_counter += 1
        order_id = str(self._order_id_counter)
        self.orders[order_id] = params
        return {"orderID": order_id}

    async def cancel_order(self, order_id: str):
        if order_id in self.orders:
            del self.orders[order_id]

    def _generate_report(self):
        """Print performance summary."""
        logger.info("--- Backtest Report ---")
        logger.info(f"Final Balance: ${self.balance:.2f}")
        logger.info(f"Total Trades: {len(self.trades)}")
        
        # Calculate PnL (Mark-to-Market needed for open positions)
        # Assuming all positions closed at 0 for simplicity or just cash balance
        pnl = self.balance - 10000.0
        logger.info(f"Net PnL: ${pnl:.2f}")
