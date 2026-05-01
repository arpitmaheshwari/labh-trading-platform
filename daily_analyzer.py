"""
Phase 4: Daily Analyzer
Orchestrates daily analysis: fetch data → calculate indicators → apply rules → store in DB
"""

import logging
from datetime import datetime
from fetch_data import fetch_ohlcv, fetch_all_symbols
from indicators import calculate_all_indicators
from trading_rules import apply_trading_rules
from db_manager import insert_suggestion, log_event
from config import WATCHLIST

logger = logging.getLogger(__name__)

# ============================================================================
# MAIN ANALYSIS FUNCTION
# ============================================================================

def analyze_symbol(symbol: str) -> dict:
    """
    Analyze a single symbol: fetch data → indicators → rules → store.

    Args:
        symbol: Stock symbol (e.g., "INFY.NS")

    Returns:
        Dictionary with analysis result and database ID
    """
    try:
        logger.info(f"Analyzing {symbol}...")

        # Step 1: Fetch data
        df = fetch_ohlcv(symbol)
        if df is None or df.empty:
            logger.warning(f"No data for {symbol}")
            log_event(f"Analysis failed: {symbol}", "WARNING", "No data from yfinance")
            return {'symbol': symbol, 'success': False, 'error': 'No data'}

        # Step 2: Calculate indicators
        df = calculate_all_indicators(df)

        # Step 3: Apply trading rules
        signal = apply_trading_rules(df)

        # Step 4: Store in database
        if signal['action'] != 'HOLD':  # Only store BUY/SELL signals
            sugg_id = insert_suggestion(
                symbol=symbol,
                action=signal['action'],
                entry_price=signal['entry_price'],
                target=signal.get('target'),
                stop_loss=signal.get('stop_loss'),
                trend_analysis=signal['trend_analysis'],
                rule_triggered=signal['rule_triggered']
            )

            if sugg_id:
                logger.info(f"✓ Signal stored: {symbol} {signal['action']} (ID: {sugg_id})")
                log_event(
                    f"Signal generated: {symbol}",
                    "INFO",
                    f"{signal['action']} @ ₹{signal['entry_price']:.2f}"
                )
                return {
                    'symbol': symbol,
                    'success': True,
                    'action': signal['action'],
                    'entry': signal['entry_price'],
                    'sugg_id': sugg_id
                }
            else:
                logger.error(f"Failed to store signal for {symbol}")
                return {'symbol': symbol, 'success': False, 'error': 'DB insert failed'}
        else:
            logger.info(f"No signal for {symbol} (HOLD)")
            return {
                'symbol': symbol,
                'success': True,
                'action': 'HOLD',
                'entry': signal['entry_price']
            }

    except Exception as e:
        logger.error(f"Error analyzing {symbol}: {str(e)}")
        log_event(f"Analysis error: {symbol}", "ERROR", str(e))
        return {'symbol': symbol, 'success': False, 'error': str(e)}

def run_daily_analysis(watchlist: list = WATCHLIST) -> dict:
    """
    Run analysis for all symbols in watchlist.

    Args:
        watchlist: List of symbols to analyze

    Returns:
        Summary dictionary with results
    """
    try:
        logger.info(f"Starting daily analysis for {len(watchlist)} symbols...")
        log_event("Daily analysis started", "INFO", f"Analyzing {len(watchlist)} symbols")

        results = {
            'timestamp': datetime.now().isoformat(),
            'total': len(watchlist),
            'success': 0,
            'buy_signals': 0,
            'sell_signals': 0,
            'hold': 0,
            'failed': 0,
            'details': []
        }

        # Analyze each symbol
        for symbol in watchlist:
            result = analyze_symbol(symbol)
            results['details'].append(result)

            if result['success']:
                results['success'] += 1
                action = result.get('action', 'HOLD')
                if action == 'BUY':
                    results['buy_signals'] += 1
                elif action == 'SELL':
                    results['sell_signals'] += 1
                else:
                    results['hold'] += 1
            else:
                results['failed'] += 1

        # Log summary
        logger.info(f"Daily analysis complete:")
        logger.info(f"  Total: {results['total']}")
        logger.info(f"  Success: {results['success']}")
        logger.info(f"  BUY: {results['buy_signals']}")
        logger.info(f"  SELL: {results['sell_signals']}")
        logger.info(f"  HOLD: {results['hold']}")
        logger.info(f"  Failed: {results['failed']}")

        log_event(
            "Daily analysis complete",
            "INFO",
            f"BUY:{results['buy_signals']} SELL:{results['sell_signals']} HOLD:{results['hold']}"
        )

        return results

    except Exception as e:
        logger.error(f"Daily analysis failed: {str(e)}")
        log_event("Daily analysis failed", "ERROR", str(e))
        return {
            'timestamp': datetime.now().isoformat(),
            'success': False,
            'error': str(e)
        }

# ============================================================================
# TEST / DEMO
# ============================================================================

if __name__ == "__main__":
    """Test daily analyzer."""
    print("\n" + "="*80)
    print("PHASE 4: Testing Daily Analyzer")
    print("="*80 + "\n")

    # Run analysis
    results = run_daily_analysis()

    # Display results
    print(f"Daily Analysis Results:")
    print(f"  Timestamp: {results.get('timestamp')}")
    print(f"  Total symbols: {results.get('total')}")
    print(f"  Success: {results.get('success')}")
    print(f"  BUY signals: {results.get('buy_signals')}")
    print(f"  SELL signals: {results.get('sell_signals')}")
    print(f"  HOLD: {results.get('hold')}")
    print(f"  Failed: {results.get('failed')}")

    print("\n  Details:")
    for detail in results.get('details', []):
        status = "✓" if detail.get('success') else "✗"
        action = detail.get('action', 'N/A')
        print(f"    {status} {detail['symbol']:12} {action:6}")

    print("\n" + "="*80)
    print("Daily Analyzer Test Complete!")
    print("="*80 + "\n")
