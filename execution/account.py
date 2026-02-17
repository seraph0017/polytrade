import os
import logging
from eth_account import Account
from web3 import Web3
from config.settings import settings

logger = logging.getLogger("polymarket_trade.execution.account")

class AccountManager:
    """
    Manages user accounts and private keys.
    """
    def __init__(self):
        self._private_key = settings.PRIVATE_KEY
        self._account = None
        self._address = None

        if not self._private_key:
            logger.warning("No private key provided in settings. Execution layer will be read-only.")
        else:
            try:
                self._account = Account.from_key(self._private_key)
                self._address = self._account.address
                logger.info(f"Loaded account: {self._address}")
            except Exception as e:
                logger.error(f"Failed to load account from private key: {e}")
                raise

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
