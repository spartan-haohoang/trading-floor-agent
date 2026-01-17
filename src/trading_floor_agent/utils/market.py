"""Market data utilities for fetching stock prices."""

from polygon import RESTClient
from dotenv import load_dotenv
import os
from datetime import datetime, timezone
import random
from trading_floor_agent.utils.database import write_market, read_market
from functools import lru_cache

load_dotenv(override=True)

polygon_api_key = os.getenv("POLYGON_API_KEY")
polygon_plan = os.getenv("POLYGON_PLAN", "free")

is_paid_polygon = polygon_plan == "paid"
is_realtime_polygon = polygon_plan == "realtime"


def is_market_open() -> bool:
    """Check if the market is currently open."""
    if not polygon_api_key:
        return False
    try:
        client = RESTClient(polygon_api_key)
        market_status = client.get_market_status()
        return market_status.market == "open"
    except Exception as e:
        print(f"Error checking market status: {e}")
        return False


def get_all_share_prices_polygon_eod() -> dict[str, float]:
    """Get all share prices from Polygon (end of day data)."""
    if not polygon_api_key:
        return {}
    try:
        client = RESTClient(polygon_api_key)
        probe = client.get_previous_close_agg("SPY")[0]
        last_close = datetime.fromtimestamp(probe.timestamp / 1000, tz=timezone.utc).date()
        results = client.get_grouped_daily_aggs(last_close, adjusted=True, include_otc=False)
        return {result.ticker: result.close for result in results}
    except Exception as e:
        print(f"Error fetching EOD prices: {e}")
        return {}


@lru_cache(maxsize=2)
def get_market_for_prior_date(today):
    """Get market data for a prior date, caching results."""
    market_data = read_market(today)
    if not market_data:
        market_data = get_all_share_prices_polygon_eod()
        if market_data:
            write_market(today, market_data)
    return market_data


def get_share_price_polygon_eod(symbol) -> float:
    """Get share price from Polygon (end of day)."""
    today = datetime.now().date().strftime("%Y-%m-%d")
    market_data = get_market_for_prior_date(today)
    return market_data.get(symbol, 0.0)


def get_share_price_polygon_min(symbol) -> float:
    """Get share price from Polygon (minute data)."""
    if not polygon_api_key:
        return 0.0
    try:
        client = RESTClient(polygon_api_key)
        result = client.get_snapshot_ticker("stocks", symbol)
        return result.min.close or result.prev_day.close
    except Exception as e:
        print(f"Error fetching minute price for {symbol}: {e}")
        return 0.0


def get_share_price_polygon(symbol) -> float:
    """Get share price from Polygon based on plan type."""
    if is_paid_polygon or is_realtime_polygon:
        return get_share_price_polygon_min(symbol)
    else:
        return get_share_price_polygon_eod(symbol)


def get_share_price(symbol) -> float:
    """Get share price, falling back to random if API fails."""
    if polygon_api_key:
        try:
            return get_share_price_polygon(symbol)
        except Exception as e:
            print(f"Was not able to use the polygon API due to {e}; using a random number")
    return float(random.randint(1, 100))
