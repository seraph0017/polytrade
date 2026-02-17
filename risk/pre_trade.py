import logging
from typing import Dict, Any

logger = logging.getLogger("polymarket_trade.risk.pre_trade")

class PreTradeRisk:
    """
    Handles pre-trade risk checks.
    """
    def __init__(self):
        # Configuration - should be loaded from settings
        self.max_order_size_usdc = 1000.0  # Max notional value per order
        self.max_position_usdc = 5000.0    # Max total exposure per token
        self.restricted_tokens = set()     # Blacklist
        
    def check_order(self, order_params: Dict[str, Any], current_positions: Dict[str, float]) -> bool:
        """
        Validates an order against risk rules.
        
        Args:
            order_params: Order details (tokenId, price, size, side)
            current_positions: Current holdings (tokenId -> size)
            
        Returns:
            True if order is safe, False otherwise.
        """
        token_id = order_params.get("tokenId")
        price = float(order_params.get("price", 0))
        size = float(order_params.get("size", 0))
        side = order_params.get("side")
        
        notional_value = price * size
        
        # 1. Token Blacklist Check
        if token_id in self.restricted_tokens:
            logger.warning(f"Risk Reject: Token {token_id} is restricted.")
            return False

        # 2. Max Order Size Check
        if notional_value > self.max_order_size_usdc:
            logger.warning(f"Risk Reject: Order value ${notional_value:.2f} exceeds limit ${self.max_order_size_usdc}.")
            return False
            
        # 3. Max Position Check (Simplified)
        current_size = current_positions.get(token_id, 0.0)
        if side == "BUY":
            new_exposure = (current_size + size) * price # Estimate
            if new_exposure > self.max_position_usdc:
                logger.warning(f"Risk Reject: New position exposure ${new_exposure:.2f} exceeds limit ${self.max_position_usdc}.")
                return False
        
        return True

    def add_restricted_token(self, token_id: str):
        self.restricted_tokens.add(token_id)
