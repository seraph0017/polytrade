from abc import ABC, abstractmethod
import logging
from typing import Dict, Any, List, Optional
from data.models import OrderBookTick
from execution.client import ClobClient
from risk.pre_trade import PreTradeRisk

logger = logging.getLogger("polymarket_trade.strategy.base")

class StrategyBase(ABC):
    """
    Abstract base class for all strategies.
    """
    def __init__(self, name: str, client: Optional[ClobClient] = None):
        self.name = name
        self.client = client
        self.risk_manager = PreTradeRisk()  # Initialize Risk Manager
        self.running = False
        self.positions: Dict[str, float] = {}  # tokenId -> size
        self.active_orders: Dict[str, Any] = {} # orderId -> orderData

    async def start(self):
        self.running = True
        logger.info(f"Strategy {self.name} started.")
        await self.on_start()

    async def stop(self):
        self.running = False
        logger.info(f"Strategy {self.name} stopped.")
        await self.on_stop()

    @abstractmethod
    async def on_start(self):
        """Called when strategy starts."""
        pass

    @abstractmethod
    async def on_stop(self):
        """Called when strategy stops."""
        pass

    @abstractmethod
    async def on_tick(self, tick: OrderBookTick):
        """Called on every new market data tick."""
        pass

    async def place_limit_order(self, token_id: str, price: float, size: float, side: str) -> Optional[str]:
        """
        Wrapper to place a limit order via the client.
        In backtest mode, this will be intercepted by the engine.
        """
        if not self.client:
            logger.warning("No client attached, cannot place order.")
            return None
        
        # Risk Check
        order_params = {
            "tokenId": token_id,
            "price": price,
            "size": size,
            "side": side
        }
        
        if not self.risk_manager.check_order(order_params, self.positions):
            logger.warning(f"Order rejected by Risk Manager: {order_params}")
            return None
        
        # Prepare params for client
        # Note: Real implementation needs to convert price/size to makerAmount/takerAmount
        # For this demo, we pass raw values and let Client (or Engine) handle.
        client_params = {
            "tokenId": token_id,
            "makerAmount": size, # Placeholder: logic to convert based on price/side needed
            "takerAmount": size * price, # Placeholder
            "price": price,
            "size": size,
            "side": side
        }
        
        response = await self.client.create_order(client_params)
        if response and "orderID" in response:
            order_id = response["orderID"]
            self.active_orders[order_id] = client_params
            logger.info(f"Strategy {self.name} placed {side} order {order_id} at {price}")
            return order_id
        return None

    async def cancel_all(self):
        """Cancel all active orders."""
        if not self.client:
            return
            
        for order_id in list(self.active_orders.keys()):
            await self.client.cancel_order(order_id)
            del self.active_orders[order_id]
