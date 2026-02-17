import logging
from strategy.base import StrategyBase
from data.models import OrderBookTick

logger = logging.getLogger("polymarket_trade.strategy.market_making")

class MarketMakingStrategy(StrategyBase):
    """
    Simple Market Making Strategy.
    Places Buy/Sell orders around the mid-price with a fixed spread.
    """
    def __init__(self, name: str, spread: float = 0.02, size: float = 10.0):
        super().__init__(name)
        self.spread = spread
        self.order_size = size
        self.target_token_id = None # Set this when starting

    async def on_start(self):
        logger.info("Market Making Strategy Ready.")

    async def on_stop(self):
        await self.cancel_all()

    async def on_tick(self, tick: OrderBookTick):
        # Filter for target token
        if self.target_token_id and tick.token_id != self.target_token_id:
            return

        # Need valid orderbook
        if not tick.bids or not tick.asks:
            return

        best_bid = tick.bids[0][0]
        best_ask = tick.asks[0][0]
        mid_price = (best_bid + best_ask) / 2

        # Calculate our quotes
        my_bid = mid_price * (1 - self.spread / 2)
        my_ask = mid_price * (1 + self.spread / 2)

        # Simple logic: Cancel old orders and place new ones
        # In prod, we would update/modify orders to avoid rate limits
        await self.cancel_all()

        # Place Buy
        await self.place_limit_order(
            token_id=tick.token_id,
            price=round(my_bid, 2),
            size=self.order_size,
            side="BUY"
        )

        # Place Sell
        await self.place_limit_order(
            token_id=tick.token_id,
            price=round(my_ask, 2),
            size=self.order_size,
            side="SELL"
        )
