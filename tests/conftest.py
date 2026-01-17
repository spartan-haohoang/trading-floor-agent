"""Pytest configuration and fixtures."""

import pytest
import os
import tempfile
import shutil
from trading_floor_agent.models.account import Account
from trading_floor_agent.utils.database import init_database, get_db_path


@pytest.fixture(scope="function")
def temp_db():
    """Create a temporary database for testing."""
    # Create temporary directory
    temp_dir = tempfile.mkdtemp()
    temp_db_path = os.path.join(temp_dir, "test_accounts.db")
    
    # Set environment variable
    os.environ["DB_PATH"] = temp_db_path
    
    # Initialize database
    init_database()
    
    yield temp_db_path
    
    # Cleanup
    shutil.rmtree(temp_dir)
    if "DB_PATH" in os.environ:
        del os.environ["DB_PATH"]


@pytest.fixture
def sample_account(temp_db):
    """Create a sample account for testing."""
    account = Account.get("TestTrader")
    account.reset("Test strategy")
    return account


@pytest.fixture
def sample_transaction():
    """Create a sample transaction."""
    from trading_floor_agent.models.account import Transaction
    from datetime import datetime
    
    return Transaction(
        symbol="AAPL",
        quantity=10,
        price=150.0,
        timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        rationale="Test purchase",
    )
