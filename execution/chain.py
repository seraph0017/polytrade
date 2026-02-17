import time
import logging
import json
from typing import Dict, Any, Optional
from eth_account import Account
from eth_account.messages import encode_typed_data
from web3 import Web3

from config.settings import settings
from execution.account import AccountManager

logger = logging.getLogger("polymarket_trade.execution.chain")

# Constants for EIP-712
CTF_EXCHANGE_CHAIN_ID = 137  # Polygon Mainnet
CTF_EXCHANGE_ADDRESS = "0x4bFb41d5B3570DeFd03C39a9A4D8dE6Bd8B8982E"  # CTF Exchange Contract

# EIP-712 Types Definition
EIP712_TYPES = {
    "EIP712Domain": [
        {"name": "name", "type": "string"},
        {"name": "version", "type": "string"},
        {"name": "chainId", "type": "uint256"},
        {"name": "verifyingContract", "type": "address"},
    ],
    "Order": [
        {"name": "salt", "type": "uint256"},
        {"name": "maker", "type": "address"},
        {"name": "signer", "type": "address"},
        {"name": "taker", "type": "address"},
        {"name": "tokenId", "type": "uint256"},
        {"name": "makerAmount", "type": "uint256"},
        {"name": "takerAmount", "type": "uint256"},
        {"name": "expiration", "type": "uint256"},
        {"name": "nonce", "type": "uint256"},
        {"name": "feeRate", "type": "uint256"},
        {"name": "side", "type": "uint256"},
        {"name": "signatureType", "type": "uint256"},
    ],
}

EIP712_DOMAIN = {
    "name": "CTF Exchange",
    "version": "1",
    "chainId": CTF_EXCHANGE_CHAIN_ID,
    "verifyingContract": CTF_EXCHANGE_ADDRESS,
}

class ChainInteractor:
    """
    Handles EIP-712 signing and chain interactions.
    """
    def __init__(self, account_manager: AccountManager):
        self.account_manager = account_manager

    def sign_order(self, order_data: Dict[str, Any]) -> str:
        """
        Generates an EIP-712 signature for an order.
        
        Args:
            order_data: Dictionary containing order fields (tokenId, makerAmount, etc.)
            
        Returns:
            The hex signature string.
        """
        if not self.account_manager.account:
            raise ValueError("Cannot sign order: No account loaded")

        # Construct the message
        message = {
            "salt": order_data.get("salt", int(time.time())), # Use current timestamp as salt if not provided
            "maker": self.account_manager.address,
            "signer": self.account_manager.address,
            "taker": "0x0000000000000000000000000000000000000000", # Open order
            "tokenId": int(order_data["tokenId"]),
            "makerAmount": int(order_data["makerAmount"]),
            "takerAmount": int(order_data["takerAmount"]),
            "expiration": int(order_data.get("expiration", 0)),
            "nonce": int(order_data.get("nonce", 0)),
            "feeRate": int(order_data.get("feeRate", 0)),
            "side": int(order_data["side"]), # 0 for Buy, 1 for Sell
            "signatureType": 0, # 0 for EOA
        }

        # Encode typed data
        encoded_data = encode_typed_data(
            domain_data=EIP712_DOMAIN,
            message_types={"Order": EIP712_TYPES["Order"]},
            message_data=message
        )

        # Sign
        signed_message = self.account_manager.account.sign_message(encoded_data)
        return signed_message.signature.hex()

    def get_order_struct(self, order_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Returns the full order structure including generated fields like salt.
        Useful for debugging or verification.
        """
        return {
            "salt": order_data.get("salt", int(time.time())),
            "maker": self.account_manager.address,
            "signer": self.account_manager.address,
            "taker": "0x0000000000000000000000000000000000000000",
            "tokenId": int(order_data["tokenId"]),
            "makerAmount": int(order_data["makerAmount"]),
            "takerAmount": int(order_data["takerAmount"]),
            "expiration": int(order_data.get("expiration", 0)),
            "nonce": int(order_data.get("nonce", 0)),
            "feeRate": int(order_data.get("feeRate", 0)),
            "side": int(order_data["side"]),
            "signatureType": 0,
        }
