import os
import logging
import aiohttp
import asyncio
from typing import Optional, Dict, List, Any
from eth_account import Account
from web3 import Web3
from config.settings import settings

logger = logging.getLogger("polymarket_trade.execution.account")

# Polygon USDC (Bridged) Address
USDC_ADDRESS = "0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174"
USDC_ABI = [
    {
        "constant": True,
        "inputs": [{"name": "_owner", "type": "address"}],
        "name": "balanceOf",
        "outputs": [{"name": "balance", "type": "uint256"}],
        "payable": False,
        "stateMutability": "view",
        "type": "function",
    },
    {
        "constant": True,
        "inputs": [],
        "name": "decimals",
        "outputs": [{"name": "", "type": "uint8"}],
        "payable": False,
        "stateMutability": "view",
        "type": "function",
    }
]

class AccountManager:
    """
    Manages user accounts, private keys, and on-chain balances.
    """
    def __init__(self):
        self._private_key = settings.PRIVATE_KEY
        self._address = Web3.to_checksum_address(settings.POLYMARKET_ADDRESS) if settings.POLYMARKET_ADDRESS else None
        self._account = None
        self._web3 = None
        self._usdc_contract = None
        self._proxy_wallet: Optional[str] = None

        if not self._private_key:
            if not self._address:
                logger.warning("No PRIVATE_KEY or POLYMARKET_ADDRESS provided. Execution layer will be fully disabled.")
            else:
                logger.info(f"Loaded Read-Only Account: {self._address}")
        else:
            try:
                self._account = Account.from_key(self._private_key)
                self._address = self._account.address
                logger.info(f"Loaded Full Account: {self._address}")
            except Exception as e:
                logger.error(f"Failed to load account from private key: {e}")
                raise


        # Initialize Web3
        try:
            self._web3 = Web3(Web3.HTTPProvider(settings.POLYGON_RPC_URL))
            if self._web3.is_connected():
                self._usdc_contract = self._web3.eth.contract(address=USDC_ADDRESS, abi=USDC_ABI)
                logger.info("Connected to Polygon RPC")
            else:
                logger.warning("Failed to connect to Polygon RPC")
        except Exception as e:
            logger.error(f"Error initializing Web3: {e}")

    @property
    def address(self) -> str:
        """Returns the checksummed address of the account."""
        return self._address

    @property
    def account(self):
        """Returns the eth_account object."""
        return self._account

    def sign_message(self, message_hash):
        """Signs a message hash."""
        if not self._account:
            raise ValueError("Account not loaded")
        return self._account.signHash(message_hash)

    async def get_proxy_wallet(self) -> Optional[str]:
        """
        Fetches the user's proxy wallet address from Gamma API.
        If already fetched, returns cached value.
        """
        if self._proxy_wallet:
            return self._proxy_wallet

        if not self._address:
            return None

        url = f"{settings.GAMMA_API_URL}/public-profile"
        params = {"walletAddress": self._address}

        try:
            proxy = settings.HTTP_PROXY or settings.HTTPS_PROXY
            async with aiohttp.ClientSession(trust_env=True) as session:
                async with session.get(url, params=params, proxy=proxy) as response:
                    if response.status == 200:
                        data = await response.json()
                        self._proxy_wallet = data.get("proxyWallet")
                        logger.info(f"Fetched Proxy Wallet: {self._proxy_wallet}")
                        return self._proxy_wallet
                    elif response.status == 404:
                         logger.warning("User profile not found. Maybe no proxy wallet deployed?")
                         return None
                    elif response.status == 422:
                        logger.warning(f"User profile/proxy wallet query rejected (422). Address: {self._address}. Fallback to EOA.")
                        return None
                    else:
                        logger.error(f"Failed to fetch proxy wallet: {response.status}")
                        return None
        except Exception as e:
            logger.error(f"Error fetching proxy wallet: {e}")
            return None

    def get_usdc_balance(self, address: str = None) -> float:
        """
        Gets USDC balance for the given address (defaults to proxy wallet if available, else EOA).
        Returns balance in USDC (float).
        This is a synchronous call using Web3.
        """
        target_address = address
        if not target_address:
            # If no address provided, prefer proxy wallet if we have it, else EOA
            target_address = self._proxy_wallet or self._address

        if not target_address or not self._usdc_contract:
            return 0.0

        try:
            balance_wei = self._usdc_contract.functions.balanceOf(target_address).call()
            decimals = 6 # USDC has 6 decimals
            return balance_wei / (10 ** decimals)
        except Exception as e:
            logger.error(f"Error fetching USDC balance for {target_address}: {e}")
            return 0.0

    async def get_portfolio_value(self, address: str = None) -> float:
        """
        Gets the total portfolio value from Data API.
        """
        target_address = address or self._proxy_wallet or self._address
        if not target_address:
            return 0.0

        url = "https://data-api.polymarket.com/value"
        params = {"user": target_address}

        try:
            proxy = settings.HTTP_PROXY or settings.HTTPS_PROXY
            async with aiohttp.ClientSession(trust_env=True) as session:
                async with session.get(url, params=params, proxy=proxy) as response:
                    if response.status == 200:
                        data = await response.json()
                        # Returns a list like [{"user": "...", "value": 123.45}]
                        if isinstance(data, list) and len(data) > 0:
                            # The 'value' field seems to be the total value
                            return float(data[0].get("value", 0.0))
                        return 0.0
                    else:
                        logger.error(f"Failed to fetch portfolio value: {response.status}")
                        return 0.0
        except Exception as e:
            logger.error(f"Error fetching portfolio value: {e}")
            return 0.0

    async def get_positions(self, address: str = None) -> List[Dict[str, Any]]:
        """
        Gets the list of active positions from Data API.
        """
        target_address = address or self._proxy_wallet or self._address
        if not target_address:
            return []

        url = "https://data-api.polymarket.com/positions"
        params = {"user": target_address}

        try:
            proxy = settings.HTTP_PROXY or settings.HTTPS_PROXY
            async with aiohttp.ClientSession(trust_env=True) as session:
                async with session.get(url, params=params, proxy=proxy) as response:
                    if response.status == 200:
                        data = await response.json()
                        # Returns a list of positions
                        return data if isinstance(data, list) else []
                    else:
                        logger.error(f"Failed to fetch positions: {response.status}")
                        return []
        except Exception as e:
            logger.error(f"Error fetching positions: {e}")
            return []

    async def get_activity(self, address: str = None, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Gets recent activity (trades) from Data API.
        Defaults to 100 to capture enough history for PnL calculation.
        """
        target_address = address or self._proxy_wallet or self._address
        if not target_address:
            return []

        url = "https://data-api.polymarket.com/activity"
        params = {"user": target_address, "limit": limit}

        try:
            proxy = settings.HTTP_PROXY or settings.HTTPS_PROXY
            async with aiohttp.ClientSession(trust_env=True) as session:
                async with session.get(url, params=params, proxy=proxy) as response:
                    if response.status == 200:
                        data = await response.json()
                        # Returns a list of activity items
                        return data if isinstance(data, list) else []
                    else:
                        logger.error(f"Failed to fetch activity: {response.status}")
                        return []
        except Exception as e:
            logger.error(f"Error fetching activity: {e}")
            return []


    async def get_open_orders(self, address: str = None) -> List[Dict[str, Any]]:
        """
        Gets open orders.
        Note: The public Data API does not expose open orders easily without auth.
        We return empty list for Read-Only mode.
        """
        if not self._private_key:
             # Read-Only mode: cannot fetch open orders from private CLOB API
             return []

        # If we had private key, we would use ClobClient to fetch.
        # Here we just return empty list as placeholder for now.
        return []
