"""
Backtesting Engine
Analyze historical signal performance to validate trading rules.
"""

import pandas as pd
import logging
from datetime import datetime, timedelta
from fetch_data import fetch_ohlcv
from indicators import calculate_all_indicators
from trading_rules import apply_trading_rules
from config import WATCHLIST

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============================================================================
# BACKTESTING
# ============================================================================

def backtest_symbol(symbol: str, days: int = 60) -> dict:
    """
    Backtest trading rules on a single symbol.

    Args:
        symbol: Stock symbol (e.g., "INFY.NS")
        days: Number of days to analyze (default: 60)

    Returns:
        Dictionary with backtest results
    """
    try:
        logger.info(f"Backtesting {symbol}...")

        # Fetch data
        df = fetch_ohlcv(symbol, days=days)
        if df is None or df.empty:
            logger.warning(f"No data for {symbol}")
            return {
                'symbol': symbol,
                'total_signals': 0,
                'winning_signals': 0,
                'losing_signals': 0,
                'win_rate': 0,
                'avg_win': 0,
                'avg_loss': 0,
                'profit_factor': 0,
                'signals': []
            }

        signals_generated = []

        # Iterate through each day and generate signals
        for i in range(20, len(df)):  # Start from day 20 to have enough indicators
            # Get data up to day i
            df_slice = df.iloc[:i+1]

            # Calculate indicators
            df_slice = calculate_all_indicators(df_slice)

            # Apply rules
            signal = apply_trading_rules(df_slice)

            # Skip HOLD signals
            if signal['action'] == 'HOLD':
                continue

            entry_price = signal['entry_price']
            target = signal['target']
            stop = signal['stop_loss']

            # Look ahead: did signal hit target or stop within next 5 days?
            lookahead_window = df.iloc[i+1:min(i+6, len(df))]

            if lookahead_window.empty:
                continue  # Not enough future data

            result = evaluate_signal(
                signal['action'],
                entry_price,
                target,
                stop,
                lookahead_window
            )

            signals_generated.append({
                'date': df.index[i],
                'symbol': symbol,
                'action': signal['action'],
                'entry_price': entry_price,
                'target': target,
                'stop_loss': stop,
                'result': result['result'],  # 'WIN', 'LOSS', 'OPEN'
                'exit_price': result['exit_price'],
                'pnl_percent': result['pnl_percent'],
                'bars_to_exit': result['bars_to_exit'],
                'rule': signal['rule_triggered']
            })

        # Calculate statistics
        winning = [s for s in signals_generated if s['result'] == 'WIN']
        losing = [s for s in signals_generated if s['result'] == 'LOSS']

        win_rate = (len(winning) / len(signals_generated) * 100) if signals_generated else 0
        avg_win = sum(s['pnl_percent'] for s in winning) / len(winning) if winning else 0
        avg_loss = sum(s['pnl_percent'] for s in losing) / len(losing) if losing else 0
        profit_factor = abs(avg_win / avg_loss) if avg_loss != 0 else 0

        result_dict = {
            'symbol': symbol,
            'total_signals': len(signals_generated),
            'winning_signals': len(winning),
            'losing_signals': len(losing),
            'open_signals': len([s for s in signals_generated if s['result'] == 'OPEN']),
            'win_rate': win_rate,
            'avg_win_percent': avg_win,
            'avg_loss_percent': avg_loss,
            'profit_factor': profit_factor,
            'signals': signals_generated
        }

        logger.info(f"✓ {symbol}: {len(signals_generated)} signals, Win Rate: {win_rate:.1f}%")
        return result_dict

    except Exception as e:
        logger.error(f"Error backtesting {symbol}: {str(e)}")
        return {
            'symbol': symbol,
            'total_signals': 0,
            'winning_signals': 0,
            'losing_signals': 0,
            'win_rate': 0,
            'error': str(e),
            'signals': []
        }

def evaluate_signal(action: str, entry: float, target: float, stop: float, lookahead: pd.DataFrame) -> dict:
    """
    Evaluate if signal hit target or stop within lookahead window.

    Args:
        action: 'BUY' or 'SELL'
        entry: Entry price
        target: Target price
        stop: Stop-loss price
        lookahead: DataFrame with next 1-5 days of data

    Returns:
        Dictionary with result details
    """
    try:
        if lookahead.empty or len(lookahead) == 0:
            return {'result': 'OPEN', 'exit_price': None, 'pnl_percent': 0, 'bars_to_exit': None}

        indices_list = lookahead.index.tolist()

        for idx, (i, row) in enumerate(lookahead.iterrows()):
            high = float(row['High'])
            low = float(row['Low'])

            if action == 'BUY':
                # Check if price hit target or stop
                if high >= target:
                    pnl = ((target - entry) / entry) * 100
                    return {
                        'result': 'WIN',
                        'exit_price': target,
                        'pnl_percent': pnl,
                        'bars_to_exit': idx + 1
                    }
                elif low <= stop:
                    pnl = ((stop - entry) / entry) * 100
                    return {
                        'result': 'LOSS',
                        'exit_price': stop,
                        'pnl_percent': pnl,
                        'bars_to_exit': idx + 1
                    }

            else:  # SELL
                # Check if price hit target or stop
                if low <= target:
                    pnl = ((entry - target) / entry) * 100
                    return {
                        'result': 'WIN',
                        'exit_price': target,
                        'pnl_percent': pnl,
                        'bars_to_exit': idx + 1
                    }
                elif high >= stop:
                    pnl = ((entry - stop) / entry) * 100
                    return {
                        'result': 'LOSS',
                        'exit_price': stop,
                        'pnl_percent': pnl,
                        'bars_to_exit': idx + 1
                    }

        # Signal still open (didn't hit target or stop)
        current_price = float(lookahead.iloc[-1]['Close'])

        if action == 'BUY':
            pnl = ((current_price - entry) / entry) * 100
        else:
            pnl = ((entry - current_price) / entry) * 100

        return {
            'result': 'OPEN',
            'exit_price': current_price,
            'pnl_percent': pnl,
            'bars_to_exit': None
        }

    except Exception as e:
        logger.error(f"Error evaluating signal: {str(e)}")
        return {'result': 'OPEN', 'exit_price': None, 'pnl_percent': 0, 'bars_to_exit': None}

def backtest_watchlist(days: int = 60) -> dict:
    """
    Backtest all symbols in watchlist.

    Args:
        days: Number of days to analyze (default: 60)

    Returns:
        Dictionary with aggregated results
    """
    logger.info(f"Starting backtest on {len(WATCHLIST)} symbols (last {days} days)...")

    results = []
    for symbol in WATCHLIST:
        result = backtest_symbol(symbol, days=days)
        results.append(result)

    # Aggregate results
    total_signals = sum(r['total_signals'] for r in results)
    total_wins = sum(r['winning_signals'] for r in results)
    total_losses = sum(r['losing_signals'] for r in results)
    overall_win_rate = (total_wins / total_signals * 100) if total_signals > 0 else 0

    aggregated = {
        'period': f'Last {days} days',
        'timestamp': datetime.now().isoformat(),
        'symbols_tested': len(WATCHLIST),
        'total_signals': total_signals,
        'total_winning_signals': total_wins,
        'total_losing_signals': total_losses,
        'overall_win_rate': overall_win_rate,
        'per_symbol_results': results
    }

    return aggregated

def print_backtest_report(backtest_results: dict):
    """
    Print formatted backtest report.

    Args:
        backtest_results: Dictionary from backtest_watchlist()
    """
    print("\n" + "="*80)
    print("BACKTESTING REPORT")
    print("="*80)
    print(f"Period: {backtest_results['period']}")
    print(f"Timestamp: {backtest_results['timestamp']}")
    print(f"Symbols Tested: {backtest_results['symbols_tested']}")
    print(f"\nAGGREGATE RESULTS:")
    print(f"  Total Signals: {backtest_results['total_signals']}")
    print(f"  Winning Signals: {backtest_results['total_winning_signals']} ✅")
    print(f"  Losing Signals: {backtest_results['total_losing_signals']} ❌")
    print(f"  Overall Win Rate: {backtest_results['overall_win_rate']:.1f}%")

    print(f"\nPER-SYMBOL BREAKDOWN:")
    print(f"{'Symbol':<12} {'Signals':>8} {'Wins':>6} {'Losses':>7} {'Win Rate':>10}")
    print("-" * 45)

    for result in backtest_results['per_symbol_results']:
        symbol = result['symbol']
        total = result['total_signals']
        wins = result['winning_signals']
        losses = result['losing_signals']
        wr = result['win_rate']

        if total > 0:
            print(f"{symbol:<12} {total:>8} {wins:>6} {losses:>7} {wr:>9.1f}%")

    print("="*80)

# ============================================================================
# TEST / DEMO
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*80)
    print("BACKTESTING ENGINE - Validate Trading Rules")
    print("="*80 + "\n")

    # Run backtest
    results = backtest_watchlist(days=60)

    # Print report
    print_backtest_report(results)

    # Interpretation
    print("\nINTERPRETATION GUIDE:")
    print("  Win Rate > 55%: Rules are working well ✅")
    print("  Win Rate 45-55%: Rules need tuning ⚠️")
    print("  Win Rate < 45%: Rules need significant changes ❌")

    print("\n" + "="*80)
    print("Backtest Complete!")
    print("="*80 + "\n")
