"""Tests for Account model."""

import pytest
from trading_floor_agent.models.account import Account, Transaction
from datetime import datetime


@pytest.mark.unit
def test_account_creation(temp_db, sample_account):
    """Test account creation."""
    assert sample_account.name == "testtrader"
    assert sample_account.balance == 10000.0
    assert sample_account.strategy == "Test strategy"
    assert sample_account.holdings == {}
    assert sample_account.transactions == []


@pytest.mark.unit
def test_account_deposit(temp_db, sample_account):
    """Test account deposit."""
    initial_balance = sample_account.balance
    sample_account.deposit(1000.0)
    assert sample_account.balance == initial_balance + 1000.0


@pytest.mark.unit
def test_account_withdraw(temp_db, sample_account):
    """Test account withdrawal."""
    initial_balance = sample_account.balance
    sample_account.withdraw(500.0)
    assert sample_account.balance == initial_balance - 500.0


@pytest.mark.unit
def test_account_withdraw_insufficient_funds(temp_db, sample_account):
    """Test withdrawal with insufficient funds."""
    with pytest.raises(ValueError, match="Insufficient funds"):
        sample_account.withdraw(20000.0)


@pytest.mark.unit
def test_account_deposit_negative(temp_db, sample_account):
    """Test deposit with negative amount."""
    with pytest.raises(ValueError, match="Deposit amount must be positive"):
        sample_account.deposit(-100.0)


@pytest.mark.unit
def test_transaction_creation(sample_transaction):
    """Test transaction creation."""
    assert sample_transaction.symbol == "AAPL"
    assert sample_transaction.quantity == 10
    assert sample_transaction.price == 150.0
    assert sample_transaction.total() == 1500.0


@pytest.mark.unit
def test_account_calculate_portfolio_value(temp_db, sample_account):
    """Test portfolio value calculation."""
    # Mock get_share_price to return a fixed price
    from unittest.mock import patch
    
    with patch("trading_floor_agent.models.account.get_share_price", return_value=100.0):
        sample_account.holdings = {"AAPL": 10}
        portfolio_value = sample_account.calculate_portfolio_value()
        assert portfolio_value == sample_account.balance + (10 * 100.0)


@pytest.mark.unit
def test_account_list_transactions(temp_db, sample_account):
    """Test listing transactions."""
    transactions = sample_account.list_transactions()
    assert isinstance(transactions, list)


@pytest.mark.unit
def test_account_get_holdings(temp_db, sample_account):
    """Test getting holdings."""
    holdings = sample_account.get_holdings()
    assert isinstance(holdings, dict)


@pytest.mark.unit
def test_account_change_strategy(temp_db, sample_account):
    """Test changing strategy."""
    new_strategy = "New test strategy"
    result = sample_account.change_strategy(new_strategy)
    assert result == "Changed strategy"
    assert sample_account.strategy == new_strategy


@pytest.mark.unit
def test_account_reset(temp_db, sample_account):
    """Test account reset."""
    sample_account.deposit(5000.0)
    sample_account.holdings = {"AAPL": 10}
    sample_account.reset("New strategy")
    
    assert sample_account.balance == 10000.0
    assert sample_account.strategy == "New strategy"
    assert sample_account.holdings == {}
    assert sample_account.transactions == []
