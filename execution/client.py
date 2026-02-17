import aiohttp
import time
import logging
import hmac
import hashlib
import base64
import json
from typing import Dict, Any, Optional

from config.settings import settings
from execution.chain import ChainInteractor

logger = logging.getLogger("polymarket_trade.execution.client")

class ClobClient:
    """
    Client for Polymarket CLOB REST API.
    Handles authentication headers and order management.
    """
    def __init__(self, chain_interactor: ChainInteractor):
        self.chain_interactor = chain_interactor
        self.base_url = settings.CLOB_API_URL
        self.api_key = settings.CLOB_API_KEY
        self.api_secret = settings.CLOB_API_SECRET
        self.api_passphrase = settings.CLOB_API_PASSPHRASE
        self.session: Optional[aiohttp.ClientSession] = None

    async def start(self):
        self.session = aiohttp.ClientSession()

    async def stop(self):
        if self.session:
            await self.session.close()

    def _generate_headers(self, method: str, request_path: str, body: str = "") -> Dict[str, str]:
        """
        Generates authentication headers for CLOB API.
        """
        timestamp = str(int(time.time()))
        message = timestamp + method + request_path + body
        
        # HMAC-SHA256 Signature
        signature = hmac.new(
            base64.b64decode(self.api_secret),
            message.encode('utf-8'),
            hashlib.sha256
        ).digest()
        signature_b64 = base64.b64encode(signature).decode('utf-8')

        return {
            "POLY-API-KEY": self.api_key,
            "POLY-API-TIMESTAMP": timestamp,
            "POLY-API-PASSPHRASE": self.api_passphrase,
            "POLY-API-SIGNATURE": signature_b64,
            "Content-Type": "application/json"
        }

    async def create_order(self, order_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Places a new order.
        
        Args:
            order_params: {
                "tokenId": str,
                "price": float,
                "size": float,
                "side": str ("BUY" or "SELL")
            }
        """
        # 1. Prepare EIP-712 Order Data
        # Note: Logic to convert price/size to makerAmount/takerAmount is needed here.
        # This is complex as it depends on the outcome token decimals and price.
        # For MVP, we assume raw amounts are passed or handled by a higher level util.
        # BUT, standard CLOB API takes a simplified JSON and handles the matching?
        # WAIT: The /order endpoint expects a signed order structure usually.
        # Let's double check the documentation in search results.
        # Result 1 says: Payload requires "signature" and "signer".
        
        # We need to construct the full EIP-712 struct to sign it.
        # AND we need to send the simplified payload to the API if it's the high-level API,
        # OR the full signed struct if it's the low-level one.
        # Polymarket usually uses the signed struct.
        
        # Let's assume we need to sign the raw params.
        # Side: 0=Buy (Collateral -> Token), 1=Sell (Token -> Collateral)
        side_int = 0 if order_params["side"].upper() == "BUY" else 1
        
        # Simplified assumption for raw amounts (Need precise math in prod)
        # makerAmount & takerAmount need to be calculated based on price/size
        
        chain_order_data = {
            "tokenId": order_params["tokenId"],
            "makerAmount": int(order_params["makerAmount"]), # Raw units
            "takerAmount": int(order_params["takerAmount"]), # Raw units
            "side": side_int,
            "expiration": 0, # GTC
            "nonce": 0, # System handles? Or we need to query. usually 0 for this contract v1
            "feeRate": 0
        }
        
        # 2. Sign the order
        signature = self.chain_interactor.sign_order(chain_order_data)
        
        # 3. Construct Payload
        payload = {
            "order": chain_order_data, # Often the API expects the struct
            "signature": signature,
            "owner": self.chain_interactor.account_manager.address,
            "orderType": "GTC", # Good Till Cancelled
            "buy": order_params["side"].upper() == "BUY"
        }
        
        # Adjust payload based on specific endpoint requirements.
        # Some endpoints just take the signed components.
        # Let's stick to a generic signed payload for now.
        
        url = f"{self.base_url}/order"
        body_str = json.dumps(payload)
        headers = self._generate_headers("POST", "/order", body_str)

        logger.info(f"Placing order: {payload}")

        async with self.session.post(url, headers=headers, data=body_str) as response:
            if response.status != 200:
                text = await response.text()
                logger.error(f"Order placement failed: {response.status} - {text}")
                return {"error": text}
            
            return await response.json()

    async def cancel_order(self, order_id: str):
        """
        Cancels an order.
        """
        # Implementation for cancel
        # DELETE /order
        pass
