"""
Phase 1 Testing Script
Run this to validate Phase 1 is working correctly.
"""

import sys
from fetch_data import fetch_ohlcv, fetch_all_symbols, get_latest_price
from config import WATCHLIST

def print_header(text):
    """Print a formatted header."""
    print(f"\n{'='*80}")
    print(f"  {text}")
    print(f"{'='*80}\n")

def test_single_symbol():
    """Test fetching a single symbol."""
    print_header("TEST 1: Fetch Single Symbol (INFY.NS)")

    try:
        df = fetch_ohlcv("INFY.NS", days=14)

        if df is None or df.empty:
            print("❌ FAILED: No data returned")
            return False

        print(f"✅ SUCCESS: Fetched {len(df)} candles\n")
        print("Data Preview (First 5 rows):")
        print(df.head().to_string())
        print(f"\nData Preview (Last 5 rows):")
        print(df.tail().to_string())

        # Validate columns
        required_cols = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume']
        if not all(col in df.columns for col in required_cols):
            print(f"\n❌ Missing columns. Expected: {required_cols}")
            print(f"   Got: {df.columns.tolist()}")
            return False

        print(f"\n✅ All required columns present: {df.columns.tolist()}")
        return True

    except Exception as e:
        print(f"❌ FAILED with error: {str(e)}")
        return False

def test_all_symbols():
    """Test fetching all symbols in watchlist."""
    print_header("TEST 2: Fetch All Symbols in Watchlist")

    try:
        all_data = fetch_all_symbols(WATCHLIST)

        if not all_data:
            print("❌ FAILED: No data fetched for any symbol")
            return False

        print(f"✅ Successfully fetched {len(all_data)}/{len(WATCHLIST)} symbols:\n")

        success_count = 0
        for symbol, df in all_data.items():
            if df is not None and not df.empty:
                close_price = float(df['Close'].iloc[-1])
                print(f"  ✅ {symbol:12} -> {len(df)} candles, Close: ₹{close_price:.2f}")
                success_count += 1
            else:
                print(f"  ❌ {symbol:12} -> Failed to fetch")

        return success_count > 0

    except Exception as e:
        print(f"❌ FAILED with error: {str(e)}")
        return False

def test_latest_prices():
    """Test fetching latest prices."""
    print_header("TEST 3: Fetch Latest Prices")

    try:
        success_count = 0
        print(f"Fetching latest prices for {len(WATCHLIST)} symbols:\n")

        for symbol in WATCHLIST:
            price_info = get_latest_price(symbol)

            if price_info:
                print(f"  ✅ {symbol:12} -> Price: ₹{price_info['price']:8.2f} | "
                      f"O: ₹{price_info['open']:8.2f} | "
                      f"H: ₹{price_info['high']:8.2f} | "
                      f"L: ₹{price_info['low']:8.2f}")
                success_count += 1
            else:
                print(f"  ❌ {symbol:12} -> Failed to fetch price")

        return success_count > 0

    except Exception as e:
        print(f"❌ FAILED with error: {str(e)}")
        return False

def main():
    """Run all tests."""
    print("\n")
    print("#" * 80)
    print("#" + " " * 78 + "#")
    print("#" + "  PHASE 1: yfinance Data Layer - Validation Tests".center(78) + "#")
    print("#" + " " * 78 + "#")
    print("#" * 80)

    results = []

    # Run tests
    results.append(("Single Symbol Fetch", test_single_symbol()))
    results.append(("All Symbols Fetch", test_all_symbols()))
    results.append(("Latest Prices", test_latest_prices()))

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
        print("ALL TESTS PASSED! Phase 1 is ready.")
        print("🎉 " * 20)
        return 0
    else:
        print("\n❌ Some tests failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
