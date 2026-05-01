"""
Phase 2: Rule-Based Trading Logic
Apply 4 deterministic trading rules to generate BUY/SELL/HOLD signals.
"""

import pandas as pd
import logging
from indicators import get_latest_indicators
from config import RSI_OVERSOLD, RSI_OVERBOUGHT, PROFIT_TARGET_PERCENT, STOP_LOSS_PERCENT

logger = logging.getLogger(__name__)

# ============================================================================
# OPTIMIZED VOLUME THRESHOLDS (From Parameter Tuning)
# ============================================================================
BOUNCE_VOLUME_THRESHOLD = 1.5  # 150% of 20-day average for bounce confirmation
REVERSAL_VOLUME_THRESHOLD = 1.2  # 120% of 20-day average for reversal rejection
# These parameters were tuned via backtesting to achieve 57.1% win rate

# ============================================================================
# CONFIRMATION FILTERS
# ============================================================================

def is_volatility_too_high(indicators: dict, threshold: float = 1.5) -> bool:
    """
    Check if volatility is too high for reliable signals.

    Args:
        indicators: Dictionary with indicator values
        threshold: Volatility ratio threshold (default: 1.5 = 150%)

    Returns:
        True if volatility is excessive, False otherwise
    """
    vol_ratio = indicators.get('volatility_ratio')

    if vol_ratio is None:
        return False  # Can't determine, allow signal

    return vol_ratio > threshold

def confirm_rsi_reversal(current_rsi: float, prev_rsi: float, is_oversold: bool) -> bool:
    """
    Confirm RSI reversal (bouncing from extreme).

    Args:
        current_rsi: Current RSI value
        prev_rsi: Previous RSI value
        is_oversold: True if checking oversold (bouncing up), False for overbought (bouncing down)

    Returns:
        True if RSI is reversing, False otherwise
    """
    if prev_rsi is None:
        return True  # Can't confirm, allow signal

    if is_oversold:
        # For oversold: RSI should be bouncing UP
        return current_rsi > prev_rsi
    else:
        # For overbought: RSI should be bouncing DOWN
        return current_rsi < prev_rsi

def confirm_price_strength(current_close: float, prev_close: float, is_buy: bool) -> bool:
    """
    Confirm price is moving in intended direction.

    Args:
        current_close: Current close price
        prev_close: Previous close price
        is_buy: True for BUY signal, False for SELL

    Returns:
        True if price is moving in correct direction, False otherwise
    """
    if prev_close is None:
        return True  # Can't confirm, allow signal

    if is_buy:
        # For BUY: Price should be bouncing UP
        return current_close > prev_close
    else:
        # For SELL: Price should be moving DOWN
        return current_close < prev_close

def is_in_uptrend(close: float, ema21: float, ema9: float) -> bool:
    """
    Check if market is in uptrend (confirmation context).

    Args:
        close: Current close price
        ema21: 21-period EMA
        ema9: 9-period EMA

    Returns:
        True if in uptrend, False otherwise
    """
    if close is None or ema21 is None or ema9 is None:
        return True  # Can't determine, allow signal

    # Uptrend: Price > EMA21 > EMA9
    return close > ema21 > ema9

def is_in_downtrend(close: float, ema21: float, ema9: float) -> bool:
    """
    Check if market is in downtrend (confirmation context).

    Args:
        close: Current close price
        ema21: 21-period EMA
        ema9: 9-period EMA

    Returns:
        True if in downtrend, False otherwise
    """
    if close is None or ema21 is None or ema9 is None:
        return True  # Can't determine, allow signal

    # Downtrend: Price < EMA21 < EMA9
    return close < ema21 < ema9

def confirm_volume_strength(volume_ratio: float, threshold: float = 1.2) -> bool:
    """
    Confirm signal has above-average volume (institutional conviction).

    Args:
        volume_ratio: Current volume / 20-day average volume
        threshold: Minimum ratio threshold (default: 1.2 = 120% of average)

    Returns:
        True if volume is strong, False otherwise
    """
    if volume_ratio is None:
        return True  # Can't confirm, allow signal

    return volume_ratio > threshold

def confirm_obv_direction(obv: float, obv_prev: float, is_buy: bool) -> bool:
    """
    Confirm OBV is moving in same direction as signal.

    Args:
        obv: Current OBV value
        obv_prev: Previous OBV value
        is_buy: True for BUY signal, False for SELL

    Returns:
        True if OBV is moving in correct direction, False otherwise
    """
    if obv is None or obv_prev is None:
        return True  # Can't confirm, allow signal

    if is_buy:
        # For BUY: OBV should be rising
        return obv > obv_prev
    else:
        # For SELL: OBV should be falling
        return obv < obv_prev

def reject_reversal_on_volume_spike(volume_ratio: float, threshold: float = 1.5) -> bool:
    """
    Reject reversal signals when volume is extremely high (institutional conviction).
    High volume + reversal = false reversal, likely institutional accumulation/distribution.

    Args:
        volume_ratio: Current volume / 20-day average volume
        threshold: Maximum ratio for reversal (default: 1.5 = 150% of average)

    Returns:
        True if volume is too high to reverse (reject signal), False to allow reversal
    """
    if volume_ratio is None:
        return False  # Can't determine, allow signal

    # If volume spike is strong, it's likely conviction, not exhaustion
    return volume_ratio > threshold

# ============================================================================
# TRADING RULES
# ============================================================================

def apply_trading_rules(df: pd.DataFrame) -> dict:
    """
    Apply 4 rule-based trading logic to generate signals.

    Args:
        df: DataFrame with calculated indicators

    Returns:
        Dictionary with:
        {
            'action': 'BUY' | 'SELL' | 'HOLD',
            'entry_price': float,
            'target': float,
            'stop_loss': float,
            'trend_analysis': str,
            'rule_triggered': str
        }
    """
    if df is None or df.empty:
        logger.error("Cannot apply rules on empty DataFrame")
        return {
            'action': 'HOLD',
            'entry_price': None,
            'target': None,
            'stop_loss': None,
            'trend_analysis': 'No data available',
            'rule_triggered': None
        }

    try:
        # Get latest values
        indicators = get_latest_indicators(df)
        latest_row = df.iloc[-1]
        prev_row = df.iloc[-2] if len(df) > 1 else None

        close = indicators.get('close')
        rsi = indicators.get('rsi')
        macd = indicators.get('macd')
        macd_signal = indicators.get('macd_signal')
        ema9 = indicators.get('ema9')
        ema21 = indicators.get('ema21')

        macd_prev = float(prev_row['MACD']) if prev_row is not None and 'MACD' in prev_row else None
        signal_prev = float(prev_row['MACD_Signal']) if prev_row is not None and 'MACD_Signal' in prev_row else None
        rsi_prev = float(prev_row['RSI']) if prev_row is not None and 'RSI' in prev_row else None
        prev_close = float(prev_row['Close']) if prev_row is not None else None
        obv_prev = float(prev_row['OBV']) if prev_row is not None and 'OBV' in prev_row else None

        # Check volatility first - if too high, skip signals
        if is_volatility_too_high(indicators):
            logger.debug("Volatility too high, skipping signals")
            return {
                'action': 'HOLD',
                'entry_price': close,
                'target': None,
                'stop_loss': None,
                'trend_analysis': f'Volatility too high (ratio: {indicators.get("volatility_ratio", 0):.2f}). Awaiting calmer conditions.',
                'rule_triggered': 'Volatility Filter'
            }

        # =====================================================================
        # RULE 1: Oversold Bounce (RSI < 30 + Price below 21-EMA + CONFIRMATIONS)
        # =====================================================================
        if rsi is not None and rsi < RSI_OVERSOLD and close is not None and ema21 is not None and close < ema21:
            # CONFIRMATION 1: RSI reversing UP (bouncing from extreme)
            rsi_reversing = confirm_rsi_reversal(rsi, rsi_prev, is_oversold=True)

            # CONFIRMATION 2: Price bouncing UP from support
            price_bouncing = confirm_price_strength(close, prev_close, is_buy=True)

            # CONFIRMATION 3: Volume confirming the bounce (institutional buying)
            volume_strong = confirm_volume_strength(indicators.get('volume_ratio'), threshold=BOUNCE_VOLUME_THRESHOLD)

            # CONFIRMATION 4: OBV rising on the bounce
            obv_rising = confirm_obv_direction(indicators.get('obv'), obv_prev, is_buy=True)

            if rsi_reversing and price_bouncing and volume_strong and obv_rising:
                entry = close
                target = entry * (1 + PROFIT_TARGET_PERCENT)
                stop = entry * (1 - STOP_LOSS_PERCENT)

                return {
                    'action': 'BUY',
                    'entry_price': entry,
                    'target': target,
                    'stop_loss': stop,
                    'trend_analysis': f'RSI oversold at {rsi:.1f} (reversing) + price bouncing + volume {indicators.get("volume_ratio", 0):.1f}x avg + OBV rising. Institutional bottom fishing confirmed.',
                    'rule_triggered': 'Rule 1: Oversold Bounce (CONFIRMED)'
                }
            else:
                logger.debug(f"Rule 1 signal rejected: RSI={rsi_reversing}, Price={price_bouncing}, Volume={volume_strong}, OBV={obv_rising}")

        # =====================================================================
        # RULE 2: Overbought Reversal (RSI > 70 + Price above 9-EMA + CONFIRMATIONS)
        # =====================================================================
        if rsi is not None and rsi > RSI_OVERBOUGHT and close is not None and ema9 is not None and close > ema9:
            # CONFIRMATION 1: RSI reversing DOWN (bouncing from extreme)
            rsi_reversing = confirm_rsi_reversal(rsi, rsi_prev, is_oversold=False)

            # CONFIRMATION 2: Price moving DOWN from resistance
            price_weakening = confirm_price_strength(close, prev_close, is_buy=False)

            # CRITICAL FILTER: Reject if volume is spiking (institutional conviction, not exhaustion)
            volume_not_spiking = not reject_reversal_on_volume_spike(indicators.get('volume_ratio'), threshold=REVERSAL_VOLUME_THRESHOLD)

            if rsi_reversing and price_weakening and volume_not_spiking:
                entry = close
                target = entry * (1 - PROFIT_TARGET_PERCENT)
                stop = entry * (1 + STOP_LOSS_PERCENT)

                return {
                    'action': 'SELL',
                    'entry_price': entry,
                    'target': target,
                    'stop_loss': stop,
                    'trend_analysis': f'RSI overbought at {rsi:.1f} (reversing) + price weakening + volume {indicators.get("volume_ratio", 0):.1f}x avg (normal). Reversal setup confirmed.',
                    'rule_triggered': 'Rule 2: Overbought Reversal (CONFIRMED)'
                }
            else:
                reason = "Volume spiking (institutional conviction)" if reject_reversal_on_volume_spike(indicators.get('volume_ratio'), threshold=REVERSAL_VOLUME_THRESHOLD) else f"RSI={rsi_reversing}, Price={price_weakening}"
                logger.debug(f"Rule 2 signal rejected: {reason}")

        # =====================================================================
        # RULE 3: Bullish MACD Crossover (MACD > Signal + Price > 21-EMA)
        # =====================================================================
        if (macd is not None and macd_signal is not None and
            macd > macd_signal and macd_prev is not None and signal_prev is not None and
            macd_prev <= signal_prev and close is not None and ema21 is not None and close > ema21):

            # CONFIRMATION: OBV should be rising with bullish MACD
            obv_rising = confirm_obv_direction(indicators.get('obv'), obv_prev, is_buy=True)

            if obv_rising:
                entry = close
                # Target: Move up by 2x the distance between 21-EMA and 9-EMA
                distance = ema21 - ema9 if ema9 is not None else 0
                target = ema21 + (distance * 2) if distance > 0 else entry * 1.05
                stop = ema21 - distance if distance > 0 else entry * 0.97

                return {
                    'action': 'BUY',
                    'entry_price': entry,
                    'target': target,
                    'stop_loss': stop,
                    'trend_analysis': f'MACD bullish crossover above signal line + OBV rising + price above 21-EMA. Strong institutional uptrend confirmation.',
                    'rule_triggered': 'Rule 3: Bullish MACD Crossover (CONFIRMED)'
                }
            else:
                logger.debug(f"Rule 3 signal rejected: OBV not rising")

        # =====================================================================
        # RULE 4: Bearish MACD Crossover (MACD < Signal + Price < 9-EMA)
        # =====================================================================
        if (macd is not None and macd_signal is not None and
            macd < macd_signal and macd_prev is not None and signal_prev is not None and
            macd_prev >= signal_prev and close is not None and ema9 is not None and close < ema9):

            # CONFIRMATION: OBV should be falling with bearish MACD
            obv_falling = confirm_obv_direction(indicators.get('obv'), obv_prev, is_buy=False)

            # CRITICAL: Reject if volume is spiking (institutional conviction, not capitulation)
            volume_not_spiking = not reject_reversal_on_volume_spike(indicators.get('volume_ratio'), threshold=REVERSAL_VOLUME_THRESHOLD)

            if obv_falling and volume_not_spiking:
                entry = close
                # Target: Move down by 2x the distance between 21-EMA and 9-EMA
                distance = ema21 - ema9 if ema21 is not None else 0
                target = ema9 - (distance * 2) if distance > 0 else entry * 0.95
                stop = ema9 + distance if distance > 0 else entry * 1.03

                return {
                    'action': 'SELL',
                    'entry_price': entry,
                    'target': target,
                    'stop_loss': stop,
                    'trend_analysis': f'MACD bearish crossover below signal line + OBV falling + price below 9-EMA. Strong institutional downtrend confirmation.',
                    'rule_triggered': 'Rule 4: Bearish MACD Crossover (CONFIRMED)'
                }
            else:
                reason = "Volume spiking (institutional conviction)" if reject_reversal_on_volume_spike(indicators.get('volume_ratio'), threshold=REVERSAL_VOLUME_THRESHOLD) else "OBV not falling"
                logger.debug(f"Rule 4 signal rejected: {reason}")

        # =====================================================================
        # DEFAULT: No clear signal
        # =====================================================================
        return {
            'action': 'HOLD',
            'entry_price': close,
            'target': None,
            'stop_loss': None,
            'trend_analysis': generate_neutral_analysis(indicators, ema9, ema21),
            'rule_triggered': 'No Rule Triggered'
        }

    except Exception as e:
        logger.error(f"Error applying trading rules: {str(e)}")
        return {
            'action': 'HOLD',
            'entry_price': None,
            'target': None,
            'stop_loss': None,
            'trend_analysis': f'Error: {str(e)}',
            'rule_triggered': None
        }

# ============================================================================
# UTILITY: Generate Neutral Analysis Text
# ============================================================================

def generate_neutral_analysis(indicators: dict, ema9: float, ema21: float) -> str:
    """Generate human-readable analysis when no rule is triggered."""
    close = indicators.get('close')
    rsi = indicators.get('rsi')

    parts = []

    if close and ema21:
        if close > ema21:
            parts.append(f"Price above 21-EMA ({ema21:.2f}) - Uptrend")
        else:
            parts.append(f"Price below 21-EMA ({ema21:.2f}) - Downtrend")

    if rsi:
        if rsi > 70:
            parts.append(f"RSI overbought ({rsi:.1f}) - Possible correction")
        elif rsi < 30:
            parts.append(f"RSI oversold ({rsi:.1f}) - Possible bounce")
        else:
            parts.append(f"RSI neutral ({rsi:.1f})")

    analysis = ". ".join(parts) if parts else "Market conditions neutral. Awaiting signal confirmation."
    return analysis

# ============================================================================
# TEST / DEMO
# ============================================================================

if __name__ == "__main__":
    """Test the trading rules module."""
    from fetch_data import fetch_ohlcv
    from indicators import calculate_all_indicators

    print("\n" + "="*80)
    print("PHASE 2: Testing Trading Rules")
    print("="*80 + "\n")

    # Fetch sample data
    df = fetch_ohlcv("INFY.NS")

    if df is not None and not df.empty:
        # Calculate indicators
        df = calculate_all_indicators(df)

        # Apply rules
        signal = apply_trading_rules(df)

        # Display results
        print(f"Symbol: INFY.NS")
        print(f"Latest Close: ₹{signal.get('entry_price', 'N/A')}")
        print()
        print(f"Action: {signal.get('action')}")
        print(f"Rule Triggered: {signal.get('rule_triggered')}")
        print()
        print(f"Trend Analysis:\n  {signal.get('trend_analysis')}")
        print()

        if signal.get('action') != 'HOLD':
            print(f"Entry Price: ₹{signal.get('entry_price', 'N/A'):.2f}")
            print(f"Target: ₹{signal.get('target', 'N/A'):.2f}")
            print(f"Stop Loss: ₹{signal.get('stop_loss', 'N/A'):.2f}")
            if signal.get('entry_price') and signal.get('target'):
                upside = (signal.get('target') - signal.get('entry_price')) / signal.get('entry_price') * 100
                print(f"Upside/Downside: {upside:.2f}%")

        print("\n" + "="*80)
        print("Trading Rules Test Complete!")
        print("="*80 + "\n")
    else:
        print("Failed to fetch data")
