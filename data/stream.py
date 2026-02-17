import asyncio
import json
import logging
import websockets
from datetime import datetime
from typing import List, Dict, Set

from config.settings import settings
from data.models import OrderBookTick
from data.storage import StorageManager

logger = logging.getLogger("polymarket_trade.data.stream")

class OrderBookStream:
    def __init__(self, storage: StorageManager):
        self.storage = storage
        self.ws_url = settings.WS_URL
        self.running = False
        self.subscribed_markets: Set[str] = set()
        self.ws = None

    async def connect(self):
        """Connect to WebSocket."""
        logger.info(f"Connecting to WebSocket: {self.ws_url}")
        self.ws = await websockets.connect(self.ws_url)
        self.running = True
        logger.info("WebSocket connected")

    async def subscribe(self, market_ids: List[str]):
        """Subscribe to market channels."""
        if not self.ws:
            logger.error("WebSocket not connected")
            return

        # Polymarket WS expects asset_ids (token_ids) usually, 
        # but for simplicity we assume we subscribe to 'market' channel with asset_ids
        # payload structure: {"type": "subscribe", "channel": "market", "assets": [...]}
        
        # Note: In a real scenario, we need to map market_id to asset_id (token_id).
        # Here we assume market_ids passed are actually token_ids (clobTokenIds).
        
        payload = {
            "assets": market_ids,
            "type": "subscribe",
            "channel": "market"
        }
        await self.ws.send(json.dumps(payload))
        self.subscribed_markets.update(market_ids)
        logger.info(f"Subscribed to {len(market_ids)} markets")

    async def _handle_message(self, message: str):
        """Parse and save message."""
        try:
            data = json.loads(message)
            
            # Example message structure check needed.
            # Assuming standard CLOB L2 update
            # [{"event_type": "price_change", "asset_id": "...", "price": "...", "size": "..."}]
            # Or snapshot
            
            # For simplicity, let's assume we receive a snapshot/update that we can parse
            # This part requires exact knowledge of WS message format.
            # Based on docs: 
            # [
            #   {
            #     "asset_id": "422178...",
            #     "bids": [{"price": "0.50", "size": "100"}],
            #     "asks": [{"price": "0.51", "size": "100"}],
            #     "timestamp": "1234567890"
            #   }
            # ]
            
            if isinstance(data, list):
                for item in data:
                    if "asset_id" in item and ("bids" in item or "asks" in item):
                        # Timestamp handling: usually string of unix timestamp in ms or seconds
                        ts_raw = item.get("timestamp")
                        if ts_raw:
                            try:
                                # Try converting from ms to seconds if needed, or just float
                                ts_val = float(ts_raw)
                                # specific logic: if > 10^11, likely ms
                                if ts_val > 10000000000:
                                    ts_val /= 1000.0
                                timestamp = datetime.fromtimestamp(ts_val)
                            except ValueError:
                                timestamp = datetime.now()
                        else:
                            timestamp = datetime.now()

                        tick = OrderBookTick(
                            market_id="unknown", # WS might not give market_id, only asset_id
                            token_id=item.get("asset_id"),
                            timestamp=timestamp,
                            bids=[[float(x['price']), float(x['size'])] for x in item.get('bids', [])],
                            asks=[[float(x['price']), float(x['size'])] for x in item.get('asks', [])]
                        )
                        self.storage.save_tick(tick)

        except Exception as e:
            logger.error(f"Error handling message: {e}")

    async def run(self):
        """Main loop."""
        while True:
            try:
                if not self.ws:
                    await self.connect()
                
                async for message in self.ws:
                    await self._handle_message(message)
                    
            except websockets.ConnectionClosed:
                logger.warning("WebSocket connection closed, reconnecting...")
                self.ws = None
                await asyncio.sleep(5)
            except Exception as e:
                logger.error(f"WebSocket error: {e}")
                await asyncio.sleep(5)
