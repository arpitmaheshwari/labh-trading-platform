"""
Phase 2 Testing Script
Validate that indicators and trading rules work correctly.
"""

import sys
from fetch_data import fetch_ohlcv, fetch_all_symbols
from indicators import calculate_all_indicators, get_latest_indicators
from trading_rules import apply_trading_rules
from config import WATCHLIST

def print_header(text):
    """Print a formatted header."""
    print(f"\n{'='*80}")
    print(f"  {text}")
    print(f"{'='*80}\n")

def test_indicators_single_symbol():
    """Test indicator calculation on a single symbol."""
    print_header("TEST 1: Calculate Indicators (Single Symbol)")

    try:
        # Fetch data
        df = fetch_ohlcv("INFY.NS")
        if df is None or df.empty:
            print("❌ FAILED: Could not fetch data")
            return False

        # Calculate indicators
        df = calculate_all_indicators(df)

        # Check if indicators were added
        required_cols = ['RSI', 'MACD', 'MACD_Signal', 'EMA9', 'EMA21']
        if not all(col in df.columns for col in required_cols):
            print(f"❌ FAILED: Missing indicator columns")
            return False

        # Get latest values
        latest = get_latest_indicators(df)
        print(f"✅ SUCCESS: Calculated indicators for INFY.NS\n")
        print("Latest Indicator Values:")
        print(f"  RSI:           {latest['rsi']:.2f}")
        print(f"  MACD:          {latest['macd']:.4f}")
        print(f"  MACD Signal:   {latest['macd_signal']:.4f}")
        print(f"  EMA9:          ₹{latest['ema9']:.2f}")
        print(f"  EMA21:         ₹{latest['ema21']:.2f}")
        print(f"  Close Price:   ₹{latest['close']:.2f}")

        return True

    except Exception as e:
        print(f"❌ FAILED with error: {str(e)}")
        return False

def test_trading_rules_single_symbol():
    """Test trading rules on a single symbol."""
    print_header("TEST 2: Apply Trading Rules (Single Symbol)")

    try:
        # Fetch data
        df = fetch_ohlcv("INFY.NS")
        if df is None or df.empty:
            print("❌ FAILED: Could not fetch data")
            return False

        # Calculate indicators
        df = calculate_all_indicators(df)

        # Apply rules
        signal = apply_trading_rules(df)

        print(f"✅ SUCCESS: Generated trading signal\n")
        print(f"Action:          {signal['action']}")
        print(f"Rule Triggered:  {signal['rule_triggered']}")
        print(f"Entry Price:     ₹{signal.get('entry_price', 'N/A'):.2f}" if signal.get('entry_price') else "Entry Price:     N/A")

        if signal['action'] != 'HOLD':
            print(f"Target:          ₹{signal.get('target', 'N/A'):.2f}")
            print(f"Stop Loss:       ₹{signal.get('stop_loss', 'N/A'):.2f}")
            if signal.get('entry_price') and signal.get('target'):
                upside = (signal.get('target') - signal.get('entry_price')) / signal.get('entry_price') * 100
                print(f"Risk/Reward:     {upside:.2f}%")

        print(f"\nTrend Analysis:")
        print(f"  {signal['trend_analysis']}")

        return True

    except Exception as e:
        print(f"❌ FAILED with error: {str(e)}")
        return False

def test_all_symbols():
    """Test indicators and rules on all symbols in watchlist."""
    print_header("TEST 3: Full Pipeline (All Symbols)")

    try:
        # Fetch all data
        all_data = fetch_all_symbols(WATCHLIST)
        if not all_data:
            print("❌ FAILED: No data fetched")
            return False

        success_count = 0
        print(f"Processing {len(all_data)} symbols:\n")

        for symbol, df in all_data.items():
            try:
                # Calculate indicators
                df = calculate_all_indicators(df)

                # Apply rules
                signal = apply_trading_rules(df)

                action = signal['action']
                rule = signal['rule_triggered']
                entry = signal.get('entry_price', 0)

                # Format output
                status = "✅" if action != 'HOLD' else "⏸️ "
                print(f"{status} {symbol:12} | {action:6} | {rule:30} | Entry: ₹{entry:8.2f}")
                success_count += 1

            except Exception as e:
                print(f"❌ {symbol:12} | Error: {str(e)[:40]}")

        print(f"\n✅ Processed {success_count}/{len(all_data)} symbols successfully")
        return success_count > 0

    except Exception as e:
        print(f"❌ FAILED with error: {str(e)}")
        return False

def test_output_format():
    """Test that output format matches specification."""
    print_header("TEST 4: Output Format Validation")

    try:
        # Fetch data
        df = fetch_ohlcv("INFY.NS")
        if df is None or df.empty:
            print("❌ FAILED: Could not fetch data")
            return False

        # Calculate indicators
        df = calculate_all_indicators(df)

        # Apply rules
        signal = apply_trading_rules(df)

        # Check required fields
        required_fields = ['action', 'entry_price', 'target', 'stop_loss', 'trend_analysis', 'rule_triggered']
        missing = [f for f in required_fields if f not in signal]

        if missing:
            print(f"❌ FAILED: Missing fields: {missing}")
            return False

        # Check action values
        if signal['action'] not in ['BUY', 'SELL', 'HOLD']:
            print(f"❌ FAILED: Invalid action: {signal['action']}")
            return False

        print(f"✅ SUCCESS: Output format valid\n")
        print("Signal Structure:")
        for key, value in signal.items():
            if key != 'trend_analysis':
                print(f"  {key:20} = {value}")
            else:
                print(f"  {key:20} = {value[:50]}...")

        return True

    except Exception as e:
        print(f"❌ FAILED with error: {str(e)}")
        return False

def main():
    """Run all tests."""
    print("\n")
    print("#" * 80)
    print("#" + " " * 78 + "#")
    print("#" + "  PHASE 2: Indicators + Rule-Based Analysis - Validation Tests".center(78) + "#")
    print("#" + " " * 78 + "#")
    print("#" * 80)

    results = []

    # Run tests
    results.append(("Indicators Calculation", test_indicators_single_symbol()))
    results.append(("Trading Rules Application", test_trading_rules_single_symbol()))
    results.append(("Full Pipeline (All Symbols)", test_all_symbols()))
    results.append(("Output Format Validation", test_output_format()))

    # Summary
    print_header("TEST SUMMARY")

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status} | {test_name}")

    print(f"\n  Total: {passed}/{total} tests passed")

    if passed == total:
        print("\n" + "🎉 " * 20)
        print("ALL TESTS PASSED! Phase 2 is ready.")
        print("🎉 " * 20)
        return 0
    else:
        print("\n❌ Some tests failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
