"""Tests for market utilities."""

import pytest
from unittest.mock import patch, MagicMock
from trading_floor_agent.utils.market import (
    get_share_price,
    is_market_open,
    get_share_price_polygon_eod,
)


@pytest.mark.unit
def test_get_share_price_without_api():
    """Test getting share price without API key."""
    with patch.dict("os.environ", {}, clear=True):
        price = get_share_price("AAPL")
        assert isinstance(price, float)
        assert 1.0 <= price <= 100.0  # Random fallback range


@pytest.mark.unit
def test_get_share_price_with_api():
    """Test getting share price with API."""
    with patch("trading_floor_agent.utils.market.polygon_api_key", "test_key"):
        with patch("trading_floor_agent.utils.market.get_share_price_polygon", return_value=150.0):
            price = get_share_price("AAPL")
            assert price == 150.0


@pytest.mark.unit
def test_is_market_open_no_key():
    """Test market open check without API key."""
    with patch.dict("os.environ", {}, clear=True):
        result = is_market_open()
        assert result is False


@pytest.mark.unit
def test_is_market_open_with_key():
    """Test market open check with API key."""
    with patch("trading_floor_agent.utils.market.polygon_api_key", "test_key"):
        with patch("trading_floor_agent.utils.market.RESTClient") as mock_client:
            mock_status = MagicMock()
            mock_status.market = "open"
            mock_client.return_value.get_market_status.return_value = mock_status
            
            result = is_market_open()
            assert result is True


@pytest.mark.unit
def test_get_share_price_polygon_eod():
    """Test getting EOD price from Polygon."""
    with patch("trading_floor_agent.utils.market.polygon_api_key", "test_key"):
        with patch("trading_floor_agent.utils.market.RESTClient") as mock_client:
            # Mock the client responses
            mock_probe = MagicMock()
            mock_probe.timestamp = 1609459200000  # 2021-01-01
            mock_client.return_value.get_previous_close_agg.return_value = [mock_probe]
            
            mock_result = MagicMock()
            mock_result.ticker = "AAPL"
            mock_result.close = 150.0
            mock_client.return_value.get_grouped_daily_aggs.return_value = [mock_result]
            
            price = get_share_price_polygon_eod()
            assert isinstance(price, dict)
