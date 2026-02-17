import pytest
import time
from unittest.mock import MagicMock
from execution.account import AccountManager
from execution.chain import ChainInteractor
from execution.client import ClobClient

@pytest.fixture
def mock_account_manager():
    manager = MagicMock(spec=AccountManager)
    manager.address = "0x1234567890123456789012345678901234567890"
    # Mock account object with sign_message
    mock_account = MagicMock()
    mock_signed_message = MagicMock()
    mock_signed_message.signature.hex.return_value = "0xsignature"
    mock_account.sign_message.return_value = mock_signed_message
    manager.account = mock_account
    return manager

def test_chain_interactor_sign_order(mock_account_manager):
    interactor = ChainInteractor(mock_account_manager)
    
    order_data = {
        "tokenId": 123,
        "makerAmount": 1000,
        "takerAmount": 2000,
        "side": 0, # Buy
        "salt": 123456789
    }
    
    signature = interactor.sign_order(order_data)
    
    assert signature == "0xsignature"
    mock_account_manager.account.sign_message.assert_called_once()

def test_clob_client_headers(mock_account_manager):
    # Setup mock settings
    interactor = ChainInteractor(mock_account_manager)
    client = ClobClient(interactor)
    
    # Mock secrets
    client.api_key = "test-key"
    client.api_secret = "dGVzdC1zZWNyZXQ=" # base64 encoded "test-secret"
    client.api_passphrase = "test-pass"
    
    headers = client._generate_headers("GET", "/orders")
    
    assert "POLY-API-KEY" in headers
    assert "POLY-API-SIGNATURE" in headers
    assert "POLY-API-TIMESTAMP" in headers
    assert headers["POLY-API-KEY"] == "test-key"
