"""
Parameter Tuning Engine
Test different volume threshold combinations to optimize win rate.
"""

import pandas as pd
import logging
from datetime import datetime
from fetch_data import fetch_ohlcv
from indicators import calculate_all_indicators
from config import WATCHLIST

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============================================================================
# PARAMETER TUNING
# ============================================================================

def backtest_with_params(symbol: str, days: int = 60,
                         bounce_vol_threshold: float = 1.2,
                         reversal_vol_threshold: float = 1.5) -> dict:
    """
    Backtest a single symbol with specific volume parameters.

    Args:
        symbol: Stock symbol
        days: Number of days to backtest
        bounce_vol_threshold: Volume ratio for bounce confirmation (Rule 1)
        reversal_vol_threshold: Volume ratio for reversal rejection (Rules 2 & 4)

    Returns:
        Dict with results for these parameters
    """
    from trading_rules import (
        is_volatility_too_high,
        confirm_rsi_reversal,
        confirm_price_strength,
        confirm_volume_strength,
        confirm_obv_direction,
        reject_reversal_on_volume_spike
    )

    try:
        # Fetch data
        df = fetch_ohlcv(symbol, days=days)
        if df is None or df.empty:
            return {
                'symbol': symbol,
                'bounce_vol': bounce_vol_threshold,
                'reversal_vol': reversal_vol_threshold,
                'total_signals': 0,
                'winning_signals': 0,
                'losing_signals': 0,
                'win_rate': 0,
                'signals': []
            }

        signals_generated = []

        # Iterate through each day
        for i in range(20, len(df)):
            df_slice = df.iloc[:i+1]
            df_slice = calculate_all_indicators(df_slice)

            # Get latest values
            from indicators import get_latest_indicators
            indicators = get_latest_indicators(df_slice)
            latest_row = df_slice.iloc[-1]
            prev_row = df_slice.iloc[-2] if len(df_slice) > 1 else None

            close = indicators.get('close')
            rsi = indicators.get('rsi')
            macd = indicators.get('macd')
            macd_signal = indicators.get('macd_signal')
            ema9 = indicators.get('ema9')
            ema21 = indicators.get('ema21')
            volume_ratio = indicators.get('volume_ratio')
            obv = indicators.get('obv')

            macd_prev = float(prev_row['MACD']) if prev_row is not None and 'MACD' in prev_row else None
            signal_prev = float(prev_row['MACD_Signal']) if prev_row is not None and 'MACD_Signal' in prev_row else None
            rsi_prev = float(prev_row['RSI']) if prev_row is not None and 'RSI' in prev_row else None
            prev_close = float(prev_row['Close']) if prev_row is not None else None
            obv_prev = float(prev_row['OBV']) if prev_row is not None and 'OBV' in prev_row else None

            # Skip if volatility too high
            if is_volatility_too_high(indicators):
                continue

            signal = None

            # RULE 1: Oversold Bounce with volume parameter
            if rsi is not None and rsi < 30 and close is not None and ema21 is not None and close < ema21:
                rsi_reversing = confirm_rsi_reversal(rsi, rsi_prev, is_oversold=True)
                price_bouncing = confirm_price_strength(close, prev_close, is_buy=True)
                volume_strong = confirm_volume_strength(volume_ratio, threshold=bounce_vol_threshold)
                obv_rising = confirm_obv_direction(obv, obv_prev, is_buy=True)

                if rsi_reversing and price_bouncing and volume_strong and obv_rising:
                    signal = {
                        'action': 'BUY',
                        'entry_price': close,
                        'target': close * 1.05,
                        'stop_loss': close * 0.97,
                        'rule': 'Rule 1: Oversold Bounce'
                    }

            # RULE 2: Overbought Reversal with volume parameter
            if signal is None and rsi is not None and rsi > 70 and close is not None and ema9 is not None and close > ema9:
                rsi_reversing = confirm_rsi_reversal(rsi, rsi_prev, is_oversold=False)
                price_weakening = confirm_price_strength(close, prev_close, is_buy=False)
                volume_not_spiking = not reject_reversal_on_volume_spike(volume_ratio, threshold=reversal_vol_threshold)

                if rsi_reversing and price_weakening and volume_not_spiking:
                    signal = {
                        'action': 'SELL',
                        'entry_price': close,
                        'target': close * 0.95,
                        'stop_loss': close * 1.03,
                        'rule': 'Rule 2: Overbought Reversal'
                    }

            # RULE 3: Bullish MACD Crossover
            if (signal is None and macd is not None and macd_signal is not None and
                macd > macd_signal and macd_prev is not None and signal_prev is not None and
                macd_prev <= signal_prev and close is not None and ema21 is not None and close > ema21):

                obv_rising = confirm_obv_direction(obv, obv_prev, is_buy=True)
                if obv_rising:
                    signal = {
                        'action': 'BUY',
                        'entry_price': close,
                        'target': ema21 + (ema21 - ema9) * 2 if ema9 is not None else close * 1.05,
                        'stop_loss': ema21 - (ema21 - ema9) if ema9 is not None else close * 0.97,
                        'rule': 'Rule 3: Bullish MACD Crossover'
                    }

            # RULE 4: Bearish MACD Crossover
            if (signal is None and macd is not None and macd_signal is not None and
                macd < macd_signal and macd_prev is not None and signal_prev is not None and
                macd_prev >= signal_prev and close is not None and ema9 is not None and close < ema9):

                obv_falling = confirm_obv_direction(obv, obv_prev, is_buy=False)
                volume_not_spiking = not reject_reversal_on_volume_spike(volume_ratio, threshold=reversal_vol_threshold)

                if obv_falling and volume_not_spiking:
                    signal = {
                        'action': 'SELL',
                        'entry_price': close,
                        'target': ema9 - (ema21 - ema9) * 2 if ema21 is not None else close * 0.95,
                        'stop_loss': ema9 + (ema21 - ema9) if ema21 is not None else close * 1.03,
                        'rule': 'Rule 4: Bearish MACD Crossover'
                    }

            # Evaluate signal if generated
            if signal is not None:
                entry_price = signal['entry_price']
                target = signal['target']
                stop = signal['stop_loss']
                lookahead_window = df.iloc[i+1:min(i+6, len(df))]

                if not lookahead_window.empty:
                    result = evaluate_signal(signal['action'], entry_price, target, stop, lookahead_window)

                    signals_generated.append({
                        'date': df.index[i],
                        'symbol': symbol,
                        'action': signal['action'],
                        'entry_price': entry_price,
                        'target': target,
                        'stop_loss': stop,
                        'result': result['result'],
                        'exit_price': result['exit_price'],
                        'pnl_percent': result['pnl_percent'],
                        'rule': signal['rule']
                    })

        # Calculate statistics
        winning = [s for s in signals_generated if s['result'] == 'WIN']
        losing = [s for s in signals_generated if s['result'] == 'LOSS']
        win_rate = (len(winning) / len(signals_generated) * 100) if signals_generated else 0

        return {
            'symbol': symbol,
            'bounce_vol': bounce_vol_threshold,
            'reversal_vol': reversal_vol_threshold,
            'total_signals': len(signals_generated),
            'winning_signals': len(winning),
            'losing_signals': len(losing),
            'open_signals': len([s for s in signals_generated if s['result'] == 'OPEN']),
            'win_rate': win_rate,
            'avg_win': sum(s['pnl_percent'] for s in winning) / len(winning) if winning else 0,
            'avg_loss': sum(s['pnl_percent'] for s in losing) / len(losing) if losing else 0,
            'signals': signals_generated
        }

    except Exception as e:
        logger.error(f"Error backtesting {symbol}: {str(e)}")
        return {
            'symbol': symbol,
            'bounce_vol': bounce_vol_threshold,
            'reversal_vol': reversal_vol_threshold,
            'total_signals': 0,
            'error': str(e)
        }

def evaluate_signal(action: str, entry: float, target: float, stop: float, lookahead: pd.DataFrame) -> dict:
    """Evaluate if signal hit target or stop within lookahead window."""
    try:
        if lookahead.empty or len(lookahead) == 0:
            return {'result': 'OPEN', 'exit_price': None, 'pnl_percent': 0}

        for idx, (i, row) in enumerate(lookahead.iterrows()):
            high = float(row['High'])
            low = float(row['Low'])

            if action == 'BUY':
                if high >= target:
                    pnl = ((target - entry) / entry) * 100
                    return {'result': 'WIN', 'exit_price': target, 'pnl_percent': pnl}
                elif low <= stop:
                    pnl = ((stop - entry) / entry) * 100
                    return {'result': 'LOSS', 'exit_price': stop, 'pnl_percent': pnl}
            else:
                if low <= target:
                    pnl = ((entry - target) / entry) * 100
                    return {'result': 'WIN', 'exit_price': target, 'pnl_percent': pnl}
                elif high >= stop:
                    pnl = ((entry - stop) / entry) * 100
                    return {'result': 'LOSS', 'exit_price': stop, 'pnl_percent': pnl}

        current_price = float(lookahead.iloc[-1]['Close'])
        if action == 'BUY':
            pnl = ((current_price - entry) / entry) * 100
        else:
            pnl = ((entry - current_price) / entry) * 100
        return {'result': 'OPEN', 'exit_price': current_price, 'pnl_percent': pnl}

    except Exception as e:
        logger.error(f"Error evaluating signal: {str(e)}")
        return {'result': 'OPEN', 'exit_price': None, 'pnl_percent': 0}

def tune_parameters(days: int = 60):
    """
    Test different volume parameter combinations.
    Find optimal parameters that maximize win rate while keeping signal count reasonable.
    """
    # Parameters to test
    bounce_vol_thresholds = [0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5]
    reversal_vol_thresholds = [1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 2.0]

    results = []

    print("\n" + "="*100)
    print("PARAMETER TUNING: Testing Volume Thresholds")
    print("="*100)
    print(f"Testing {len(bounce_vol_thresholds)} bounce thresholds × {len(reversal_vol_thresholds)} reversal thresholds")
    print(f"= {len(bounce_vol_thresholds) * len(reversal_vol_thresholds)} combinations across {len(WATCHLIST)} symbols\n")

    combo_count = 0
    total_combos = len(bounce_vol_thresholds) * len(reversal_vol_thresholds)

    for bounce_vol in bounce_vol_thresholds:
        for reversal_vol in reversal_vol_thresholds:
            combo_count += 1
            print(f"[{combo_count}/{total_combos}] Testing Bounce={bounce_vol:.1f}x, Reversal={reversal_vol:.1f}x...", end=" ")

            # Test on all symbols
            total_signals = 0
            total_wins = 0
            total_losses = 0

            for symbol in WATCHLIST:
                result = backtest_with_params(symbol, days, bounce_vol, reversal_vol)
                total_signals += result.get('total_signals', 0)
                total_wins += result.get('winning_signals', 0)
                total_losses += result.get('losing_signals', 0)

            win_rate = (total_wins / total_signals * 100) if total_signals > 0 else 0

            results.append({
                'bounce_vol': bounce_vol,
                'reversal_vol': reversal_vol,
                'total_signals': total_signals,
                'total_wins': total_wins,
                'total_losses': total_losses,
                'win_rate': win_rate
            })

            status = "✅" if win_rate >= 55 else "⚠️" if win_rate >= 50 else "❌"
            print(f"Signals={total_signals:2d}, Wins={total_wins:2d}, Rate={win_rate:5.1f}% {status}")

    # Find best results
    print("\n" + "="*100)
    print("RESULTS: Top 10 Parameter Combinations")
    print("="*100)

    results_sorted = sorted(results, key=lambda x: (x['win_rate'], x['total_signals']), reverse=True)

    print(f"{'Rank':<6} {'Bounce Vol':<12} {'Reversal Vol':<14} {'Signals':<10} {'Wins':<8} {'Win Rate':<12} {'Status':<8}")
    print("-" * 100)

    for idx, r in enumerate(results_sorted[:10], 1):
        status = "✅ EXCELLENT" if r['win_rate'] >= 55 else "⚠️ GOOD" if r['win_rate'] >= 50 else "❌ NEEDS WORK"
        print(f"{idx:<6} {r['bounce_vol']:.1f}x{'':<7} {r['reversal_vol']:.1f}x{'':<9} {r['total_signals']:<10} {r['total_wins']:<8} {r['win_rate']:>5.1f}%{'':<5} {status:<8}")

    # Recommendation
    best = results_sorted[0]
    print("\n" + "="*100)
    print("RECOMMENDATION")
    print("="*100)
    print(f"\n✅ OPTIMAL PARAMETERS FOUND:")
    print(f"   Bounce Volume Threshold: {best['bounce_vol']:.1f}x (confirm bounce if volume > {best['bounce_vol']:.1f}x average)")
    print(f"   Reversal Volume Threshold: {best['reversal_vol']:.1f}x (reject reversal if volume > {best['reversal_vol']:.1f}x average)")
    print(f"\n📊 EXPECTED PERFORMANCE:")
    print(f"   Total Signals/Month: ~{best['total_signals']*2:.0f} (extrapolated)")
    print(f"   Win Rate: {best['win_rate']:.1f}%")
    print(f"   Wins/Month: ~{best['total_wins']*2:.0f}")
    print(f"   Expected Return: ~{(best['win_rate']/100 * 5 - (1-best['win_rate']/100) * 3):.1f}% per signal")

    if best['win_rate'] >= 55:
        print(f"\n✅ STATUS: READY FOR LIVE TRADING")
        print(f"   Win rate {best['win_rate']:.1f}% exceeds 55% target.")
        print(f"   Proceed with 2-week paper trading validation.")
    elif best['win_rate'] >= 50:
        print(f"\n⚠️ STATUS: BORDERLINE - NEEDS MINOR TUNING")
        print(f"   Win rate {best['win_rate']:.1f}% is acceptable but below target.")
        print(f"   Consider fine-tuning individual rule parameters next.")
    else:
        print(f"\n❌ STATUS: NEEDS SIGNIFICANT WORK")
        print(f"   Win rate {best['win_rate']:.1f}% is still below acceptable threshold.")
        print(f"   May need to revisit rule logic or parameter ranges.")

    print("\n" + "="*100 + "\n")

    return results_sorted

# ============================================================================
# TEST / DEMO
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*100)
    print("PARAMETER TUNING ENGINE - Find Optimal Volume Thresholds")
    print("="*100 + "\n")

    results = tune_parameters(days=60)

    # Save results to file for analysis
    import json
    with open('tuning_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    print("💾 Results saved to tuning_results.json\n")
