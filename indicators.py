"""
Phase 2: Technical Indicators
Calculate RSI, MACD, 9-EMA, 21-EMA, ATR, Bollinger Bands on OHLCV data.
"""

import pandas as pd
import numpy as np
import logging
from config import RSI_PERIOD, EMA_9_PERIOD, EMA_21_PERIOD, MACD_FAST, MACD_SLOW, MACD_SIGNAL

logger = logging.getLogger(__name__)

# Volatility Parameters
ATR_PERIOD = 14
BB_PERIOD = 20
BB_STD = 2

# ============================================================================
# RSI (Relative Strength Index)
# ============================================================================

def calculate_rsi(prices: pd.Series, period: int = RSI_PERIOD) -> pd.Series:
    """
    Calculate Relative Strength Index (RSI).

    Args:
        prices: Series of closing prices
        period: RSI period (default: 14)

    Returns:
        Series with RSI values (0-100)
    """
    try:
        # Calculate price changes
        delta = prices.diff()

        # Separate gains and losses
        gain = delta.where(delta > 0, 0)
        loss = -delta.where(delta < 0, 0)

        # Calculate average gain and loss
        avg_gain = gain.rolling(window=period, min_periods=1).mean()
        avg_loss = loss.rolling(window=period, min_periods=1).mean()

        # Calculate RS and RSI
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))

        return rsi

    except Exception as e:
        logger.error(f"Error calculating RSI: {str(e)}")
        return pd.Series(dtype=float)

# ============================================================================
# MACD (Moving Average Convergence Divergence)
# ============================================================================

def calculate_macd(prices: pd.Series,
                   fast: int = MACD_FAST,
                   slow: int = MACD_SLOW,
                   signal: int = MACD_SIGNAL) -> tuple:
    """
    Calculate MACD and signal line.

    Args:
        prices: Series of closing prices
        fast: Fast EMA period (default: 12)
        slow: Slow EMA period (default: 26)
        signal: Signal line period (default: 9)

    Returns:
        Tuple of (macd_line, signal_line, histogram)
    """
    try:
        # Calculate EMAs
        ema_fast = prices.ewm(span=fast, adjust=False).mean()
        ema_slow = prices.ewm(span=slow, adjust=False).mean()

        # Calculate MACD line
        macd_line = ema_fast - ema_slow

        # Calculate signal line
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()

        # Calculate histogram
        histogram = macd_line - signal_line

        return macd_line, signal_line, histogram

    except Exception as e:
        logger.error(f"Error calculating MACD: {str(e)}")
        return pd.Series(dtype=float), pd.Series(dtype=float), pd.Series(dtype=float)

# ============================================================================
# EMA (Exponential Moving Average)
# ============================================================================

def calculate_ema(prices: pd.Series, period: int) -> pd.Series:
    """
    Calculate Exponential Moving Average.

    Args:
        prices: Series of closing prices
        period: EMA period

    Returns:
        Series with EMA values
    """
    try:
        return prices.ewm(span=period, adjust=False).mean()
    except Exception as e:
        logger.error(f"Error calculating EMA({period}): {str(e)}")
        return pd.Series(dtype=float)

# ============================================================================
# MAIN: Calculate All Indicators
# ============================================================================

def calculate_all_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate all technical indicators for a DataFrame.

    Args:
        df: DataFrame with columns: Date, Open, High, Low, Close, Volume

    Returns:
        DataFrame with added columns: RSI, MACD, MACD_Signal, MACD_Hist, EMA9, EMA21
    """
    try:
        if df is None or df.empty:
            logger.error("Cannot calculate indicators on empty DataFrame")
            return df

        # Make a copy to avoid modifying original
        df = df.copy()

        # Validate required columns
        required_cols = ['Close']
        if not all(col in df.columns for col in required_cols):
            logger.error(f"Missing required column 'Close'")
            return df

        logger.info(f"Calculating indicators for {len(df)} candles...")

        # Calculate RSI
        df['RSI'] = calculate_rsi(df['Close'], RSI_PERIOD)

        # Calculate MACD
        df['MACD'], df['MACD_Signal'], df['MACD_Hist'] = calculate_macd(
            df['Close'],
            MACD_FAST,
            MACD_SLOW,
            MACD_SIGNAL
        )

        # Calculate EMAs
        df['EMA9'] = calculate_ema(df['Close'], EMA_9_PERIOD)
        df['EMA21'] = calculate_ema(df['Close'], EMA_21_PERIOD)

        logger.info("✓ Indicators calculated successfully")
        logger.debug(f"New columns: RSI, MACD, MACD_Signal, MACD_Hist, EMA9, EMA21")

        # Calculate volatility indicators
        df['ATR'] = calculate_atr(df)
        df['BB_Upper'], df['BB_Middle'], df['BB_Lower'], df['BB_Width'] = calculate_bollinger_bands(df['Close'])
        df['Volatility_Ratio'] = calculate_volatility_ratio(df)

        # Calculate volume indicators
        df['OBV'] = calculate_obv(df)
        df['Avg_Volume'] = calculate_avg_volume(df)
        df['Volume_Ratio'] = calculate_volume_ratio(df)

        logger.info("✓ Indicators calculated successfully")
        logger.debug(f"New columns: RSI, MACD, MACD_Signal, MACD_Hist, EMA9, EMA21, ATR, BB_Width, Volatility_Ratio, OBV, Avg_Volume, Volume_Ratio")

        return df

    except Exception as e:
        logger.error(f"Error calculating indicators: {str(e)}")
        return df

# ============================================================================
# VOLATILITY: ATR (Average True Range)
# ============================================================================

def calculate_atr(df: pd.DataFrame, period: int = ATR_PERIOD) -> pd.Series:
    """
    Calculate Average True Range (ATR) - volatility indicator.

    Args:
        df: DataFrame with OHLC data
        period: ATR period (default: 14)

    Returns:
        Series with ATR values
    """
    try:
        high_low = df['High'] - df['Low']
        high_close = abs(df['High'] - df['Close'].shift())
        low_close = abs(df['Low'] - df['Close'].shift())

        tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        atr = tr.rolling(window=period, min_periods=1).mean()

        return atr

    except Exception as e:
        logger.error(f"Error calculating ATR: {str(e)}")
        return pd.Series(dtype=float)

# ============================================================================
# VOLATILITY: Bollinger Bands
# ============================================================================

def calculate_bollinger_bands(prices: pd.Series, period: int = BB_PERIOD, std_mult: float = BB_STD):
    """
    Calculate Bollinger Bands - volatility and overbought/oversold.

    Args:
        prices: Series of closing prices
        period: Period for moving average (default: 20)
        std_mult: Standard deviation multiplier (default: 2)

    Returns:
        Tuple of (upper_band, middle_band, lower_band, bb_width)
    """
    try:
        middle = prices.rolling(window=period, min_periods=1).mean()
        std = prices.rolling(window=period, min_periods=1).std()

        upper = middle + (std * std_mult)
        lower = middle - (std * std_mult)
        width = upper - lower

        return upper, middle, lower, width

    except Exception as e:
        logger.error(f"Error calculating Bollinger Bands: {str(e)}")
        return pd.Series(dtype=float), pd.Series(dtype=float), pd.Series(dtype=float), pd.Series(dtype=float)

# ============================================================================
# VOLATILITY: Volatility Ratio
# ============================================================================

def calculate_volatility_ratio(df: pd.DataFrame, lookback: int = 20) -> pd.Series:
    """
    Calculate volatility ratio: Current ATR / Average ATR (last 20 days).

    Use to filter signals when volatility is too high.

    Args:
        df: DataFrame with ATR column
        lookback: Period for average ATR (default: 20)

    Returns:
        Series with volatility ratio
    """
    try:
        if 'ATR' not in df.columns:
            return pd.Series(dtype=float)

        atr = df['ATR']
        avg_atr = atr.rolling(window=lookback, min_periods=1).mean()

        # Avoid division by zero
        volatility_ratio = atr / avg_atr.replace(0, 1)

        return volatility_ratio

    except Exception as e:
        logger.error(f"Error calculating volatility ratio: {str(e)}")
        return pd.Series(dtype=float)

# ============================================================================
# VOLUME: On-Balance Volume (OBV)
# ============================================================================

def calculate_obv(df: pd.DataFrame) -> pd.Series:
    """
    Calculate On-Balance Volume (OBV).
    Accumulates volume on up days and subtracts on down days.

    Args:
        df: DataFrame with Close and Volume columns

    Returns:
        Series with OBV values
    """
    try:
        if 'Close' not in df.columns or 'Volume' not in df.columns:
            return pd.Series(dtype=float)

        # Determine direction of price change
        price_change = df['Close'].diff()

        # OBV accumulation: +volume on up day, -volume on down day
        obv_series = df['Volume'].copy()
        obv_series[price_change < 0] = -df['Volume'][price_change < 0]
        obv_series[price_change == 0] = 0

        # Cumulative sum to get OBV
        obv = obv_series.cumsum()

        return obv

    except Exception as e:
        logger.error(f"Error calculating OBV: {str(e)}")
        return pd.Series(dtype=float)

# ============================================================================
# VOLUME: Average Volume & Volume Confirmation
# ============================================================================

def calculate_avg_volume(df: pd.DataFrame, period: int = 20) -> pd.Series:
    """
    Calculate rolling average of volume.

    Args:
        df: DataFrame with Volume column
        period: Period for moving average (default: 20)

    Returns:
        Series with average volume values
    """
    try:
        if 'Volume' not in df.columns:
            return pd.Series(dtype=float)

        avg_vol = df['Volume'].rolling(window=period, min_periods=1).mean()
        return avg_vol

    except Exception as e:
        logger.error(f"Error calculating average volume: {str(e)}")
        return pd.Series(dtype=float)

def calculate_volume_ratio(df: pd.DataFrame, period: int = 20) -> pd.Series:
    """
    Calculate volume ratio: Current Volume / Average Volume (last 20 days).

    Use to confirm signal strength based on volume.
    - Ratio > 1.2 = Above-average volume (strong signal)
    - Ratio < 0.8 = Below-average volume (weak signal)

    Args:
        df: DataFrame with Volume column
        period: Period for average (default: 20)

    Returns:
        Series with volume ratio
    """
    try:
        if 'Volume' not in df.columns:
            return pd.Series(dtype=float)

        current_vol = df['Volume']
        avg_vol = current_vol.rolling(window=period, min_periods=1).mean()

        # Avoid division by zero
        vol_ratio = current_vol / avg_vol.replace(0, 1)

        return vol_ratio

    except Exception as e:
        logger.error(f"Error calculating volume ratio: {str(e)}")
        return pd.Series(dtype=float)

# ============================================================================
# UTILITY: Get Latest Indicator Values
# ============================================================================

def get_latest_indicators(df: pd.DataFrame) -> dict:
    """
    Get the latest indicator values from a DataFrame.

    Args:
        df: DataFrame with calculated indicators

    Returns:
        Dictionary with latest indicator values
    """
    if df is None or df.empty:
        return {}

    try:
        latest = df.iloc[-1]

        return {
            'rsi': float(latest['RSI']) if 'RSI' in df.columns else None,
            'macd': float(latest['MACD']) if 'MACD' in df.columns else None,
            'macd_signal': float(latest['MACD_Signal']) if 'MACD_Signal' in df.columns else None,
            'macd_hist': float(latest['MACD_Hist']) if 'MACD_Hist' in df.columns else None,
            'ema9': float(latest['EMA9']) if 'EMA9' in df.columns else None,
            'ema21': float(latest['EMA21']) if 'EMA21' in df.columns else None,
            'close': float(latest['Close']) if 'Close' in df.columns else None,
            'atr': float(latest['ATR']) if 'ATR' in df.columns else None,
            'bb_width': float(latest['BB_Width']) if 'BB_Width' in df.columns else None,
            'volatility_ratio': float(latest['Volatility_Ratio']) if 'Volatility_Ratio' in df.columns else None,
            'obv': float(latest['OBV']) if 'OBV' in df.columns else None,
            'avg_volume': float(latest['Avg_Volume']) if 'Avg_Volume' in df.columns else None,
            'volume_ratio': float(latest['Volume_Ratio']) if 'Volume_Ratio' in df.columns else None,
            'volume': float(latest['Volume']) if 'Volume' in df.columns else None,
        }

    except Exception as e:
        logger.error(f"Error getting latest indicators: {str(e)}")
        return {}

# ============================================================================
# TEST / DEMO
# ============================================================================

if __name__ == "__main__":
    """Test the indicators module."""
    from fetch_data import fetch_ohlcv

    print("\n" + "="*80)
    print("PHASE 2: Testing Technical Indicators")
    print("="*80 + "\n")

    # Fetch sample data
    df = fetch_ohlcv("INFY.NS")

    if df is not None and not df.empty:
        # Calculate indicators
        df = calculate_all_indicators(df)

        # Display results
        print("DataFrame with Indicators:")
        print(df[['Date', 'Close', 'RSI', 'MACD', 'MACD_Signal', 'EMA9', 'EMA21']].to_string())

        # Get latest values
        print("\n\nLatest Indicator Values:")
        latest = get_latest_indicators(df)
        for key, value in latest.items():
            if value is not None:
                print(f"  {key.upper():15} = {value:.2f}")

        print("\n" + "="*80)
        print("Indicators Test Complete!")
        print("="*80 + "\n")
    else:
        print("Failed to fetch data")
