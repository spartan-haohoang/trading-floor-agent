"""Integration tests for trading floor."""

import pytest
from trading_floor_agent.models.account import Account
from trading_floor_agent.utils.database import write_account, read_account, write_log, read_log


@pytest.mark.integration
def test_account_persistence(temp_db):
    """Test account persistence in database."""
    # Create account
    account = Account.get("IntegrationTest")
    account.reset("Integration test strategy")
    account.deposit(5000.0)
    
    # Reload from database
    account2 = Account.get("IntegrationTest")
    assert account2.balance == 15000.0
    assert account2.strategy == "Integration test strategy"


@pytest.mark.integration
def test_logging(temp_db):
    """Test logging functionality."""
    write_log("TestTrader", "test", "Test log message")
    logs = read_log("TestTrader", last_n=1)
    assert len(logs) == 1
    timestamp, log_type, message = logs[0]
    assert log_type == "test"
    assert message == "Test log message"


@pytest.mark.integration
def test_account_transactions(temp_db):
    """Test account transaction flow."""
    account = Account.get("TransactionTest")
    account.reset("Transaction test")
    
    # Mock get_share_price
    from unittest.mock import patch
    
    with patch("trading_floor_agent.models.account.get_share_price", return_value=100.0):
        initial_balance = account.balance
        
        # Buy shares
        account.buy_shares("AAPL", 10, "Test purchase")
        assert account.balance < initial_balance
        assert account.holdings.get("AAPL", 0) == 10
        assert len(account.transactions) == 1
        
        # Sell shares
        account.sell_shares("AAPL", 5, "Test sale")
        assert account.holdings.get("AAPL", 0) == 5
        assert len(account.transactions) == 2
