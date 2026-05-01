"""
Phase 1: Fetch Historical OHLCV Data
Downloads 14-day historical OHLCV data from yfinance.
No authentication needed - completely free and firewall-safe.
"""

import yfinance as yf
import pandas as pd
import logging
from datetime import datetime
from config import WATCHLIST, DAYS_HISTORY, DATA_INTERVAL, LOG_LEVEL

# ============================================================================
# SETUP LOGGING
# ============================================================================

logging.basicConfig(
    level=LOG_LEVEL,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('trading_bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ============================================================================
# FETCH DATA FUNCTIONS
# ============================================================================

def fetch_ohlcv(symbol: str, days: int = DAYS_HISTORY) -> pd.DataFrame:
    """
    Fetch historical OHLCV data for a symbol from yfinance.

    Args:
        symbol: Stock symbol (e.g., "INFY.NS")
        days: Number of days of history to fetch (default: 14)

    Returns:
        DataFrame with columns: Open, High, Low, Close, Volume
        Index: Date

    Raises:
        Exception: If data fetch fails
    """
    try:
        logger.info(f"Fetching {days} days of data for {symbol}...")

        # Download data from yfinance
        df = yf.download(
            symbol,
            period=f"{days}d",
            interval=DATA_INTERVAL,
            progress=False  # Suppress progress bar
        )

        # Validate data
        if df.empty:
            logger.error(f"No data returned for {symbol}")
            return None

        if len(df) < days - 2:  # Allow 2-day tolerance for weekends/holidays
            logger.warning(f"Expected {days} days, got {len(df)} for {symbol}")

        # Reset index to make Date a column
        df.reset_index(inplace=True)

        logger.info(f"✓ Successfully fetched {len(df)} candles for {symbol}")
        logger.debug(f"Columns: {df.columns.tolist()}")
        logger.debug(f"Date range: {df['Date'].min()} to {df['Date'].max()}")

        return df

    except Exception as e:
        logger.error(f"✗ Failed to fetch data for {symbol}: {str(e)}")
        return None

def fetch_all_symbols(watchlist: list = WATCHLIST) -> dict:
    """
    Fetch data for all symbols in watchlist.

    Args:
        watchlist: List of symbols to fetch (default: WATCHLIST from config)

    Returns:
        Dictionary: {symbol: DataFrame, symbol: DataFrame, ...}
        Failed symbols are skipped.
    """
    logger.info(f"Fetching data for {len(watchlist)} symbols...")
    results = {}

    for symbol in watchlist:
        df = fetch_ohlcv(symbol)
        if df is not None:
            results[symbol] = df
        else:
            logger.warning(f"Skipping {symbol} due to fetch failure")

    logger.info(f"Successfully fetched {len(results)}/{len(watchlist)} symbols")
    return results

def get_latest_price(symbol: str) -> dict:
    """
    Get the latest price and basic info for a symbol.

    Args:
        symbol: Stock symbol (e.g., "INFY.NS")

    Returns:
        Dictionary with: {
            'symbol': str,
            'price': float,
            'open': float,
            'high': float,
            'low': float,
            'volume': int,
            'timestamp': datetime
        }
    """
    try:
        logger.info(f"Fetching latest price for {symbol}...")

        # Fetch 1 day to get latest data
        df = yf.download(symbol, period="1d", interval=DATA_INTERVAL, progress=False)

        if df.empty:
            logger.error(f"No latest price data for {symbol}")
            return None

        # Get latest row
        latest = df.iloc[-1]

        result = {
            'symbol': symbol,
            'price': float(latest['Close'].iloc[0]) if hasattr(latest['Close'], 'iloc') else float(latest['Close']),
            'open': float(latest['Open'].iloc[0]) if hasattr(latest['Open'], 'iloc') else float(latest['Open']),
            'high': float(latest['High'].iloc[0]) if hasattr(latest['High'], 'iloc') else float(latest['High']),
            'low': float(latest['Low'].iloc[0]) if hasattr(latest['Low'], 'iloc') else float(latest['Low']),
            'volume': int(latest['Volume'].iloc[0]) if hasattr(latest['Volume'], 'iloc') else int(latest['Volume']),
            'timestamp': datetime.now()
        }

        logger.info(f"✓ {symbol}: ₹{result['price']}")
        return result

    except Exception as e:
        logger.error(f"✗ Failed to get latest price for {symbol}: {str(e)}")
        return None

# ============================================================================
# TEST / DEMO
# ============================================================================

def print_dataframe(df: pd.DataFrame, symbol: str = "Unknown"):
    """Pretty print a DataFrame."""
    print(f"\n{'='*80}")
    print(f"Symbol: {symbol}")
    print(f"{'='*80}")
    print(df.to_string())
    print(f"{'='*80}\n")

if __name__ == "__main__":
    """
    Test the fetch_data module.
    Run: python fetch_data.py
    """

    print("\n" + "="*80)
    print("PHASE 1: Testing yfinance Data Fetching")
    print("="*80 + "\n")

    # Test 1: Fetch single symbol
    print("TEST 1: Fetching single symbol (INFY.NS)...")
    df = fetch_ohlcv("INFY.NS")
    if df is not None:
        print_dataframe(df, "INFY.NS")
        print(f"✓ SUCCESS: Fetched {len(df)} rows")
    else:
        print("✗ FAILED: Could not fetch data")

    # Test 2: Fetch all symbols in watchlist
    print("\nTEST 2: Fetching all symbols in watchlist...")
    all_data = fetch_all_symbols()
    for symbol, df in all_data.items():
        print(f"  ✓ {symbol}: {len(df)} candles")

    # Test 3: Get latest prices
    print("\nTEST 3: Fetching latest prices...")
    for symbol in WATCHLIST[:3]:  # First 3 symbols
        price_info = get_latest_price(symbol)
        if price_info:
            print(f"  ✓ {symbol}: ₹{price_info['price']:.2f}")

    print("\n" + "="*80)
    print("Phase 1 Testing Complete!")
    print("="*80 + "\n")
