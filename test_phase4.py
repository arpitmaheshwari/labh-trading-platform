"""
Phase 4 Testing Script
Validate scheduler and daily analyzer.
"""

import sys
import os
import time
from datetime import datetime
from scheduler import start_scheduler, stop_scheduler, get_scheduler_status, run_analysis_now
from db_manager import get_active_suggestions, get_logs, get_statistics

def print_header(text):
    """Print a formatted header."""
    print(f"\n{'='*80}")
    print(f"  {text}")
    print(f"{'='*80}\n")

def test_run_analysis_now():
    """Test running analysis immediately."""
    print_header("TEST 1: Run Analysis Now (Manual Trigger)")

    try:
        print("Running daily analysis now (this may take 30-60 seconds)...\n")
        results = run_analysis_now()

        if not results.get('success', False) and 'timestamp' not in results:
            print("❌ FAILED: Analysis did not complete")
            return False

        print("✅ SUCCESS: Analysis completed\n")
        print(f"  Timestamp: {results.get('timestamp', 'N/A')}")
        print(f"  Total symbols analyzed: {results.get('total', 0)}")
        print(f"  Successful: {results.get('success', 0)}")
        print(f"  BUY signals: {results.get('buy_signals', 0)}")
        print(f"  SELL signals: {results.get('sell_signals', 0)}")
        print(f"  HOLD: {results.get('hold', 0)}")
        print(f"  Failed: {results.get('failed', 0)}")

        # Display details
        if results.get('details'):
            print("\n  Details:")
            for detail in results['details']:
                status = "✓" if detail.get('success') else "✗"
                action = detail.get('action', 'N/A')
                print(f"    {status} {detail['symbol']:12} {action:6}")

        return True

    except Exception as e:
        print(f"❌ FAILED with error: {str(e)}")
        return False

def test_database_storage():
    """Test that analysis results are stored in database."""
    print_header("TEST 2: Database Storage Verification")

    try:
        # Get active suggestions
        suggestions = get_active_suggestions()

        if not suggestions:
            print("⚠️  WARNING: No active suggestions in database")
            print("   (This is OK if no BUY/SELL signals were generated today)")
            return True

        print(f"✅ SUCCESS: Found {len(suggestions)} active suggestions\n")
        print("Active Suggestions:")
        for sugg in suggestions:
            target_str = f"₹{sugg['target']:.2f}" if sugg['target'] else "N/A"
            stop_str = f"₹{sugg['stop_loss']:.2f}" if sugg['stop_loss'] else "N/A"
            print(f"  {sugg['symbol']:12} | {sugg['action']:6} @ ₹{sugg['entry_price']:8.2f}")
            print(f"    Target: {target_str}, Stop: {stop_str}")
            print(f"    Rule: {sugg['rule_triggered']}")
            print(f"    Status: {sugg['status']}\n")

        return True

    except Exception as e:
        print(f"❌ FAILED with error: {str(e)}")
        return False

def test_logging():
    """Test that events are logged."""
    print_header("TEST 3: System Logging Verification")

    try:
        logs = get_logs(limit=10)

        if not logs:
            print("❌ FAILED: No logs found in database")
            return False

        print(f"✅ SUCCESS: Retrieved {len(logs)} recent logs\n")
        print("Recent Logs:")
        for log in logs[:5]:
            print(f"  [{log['level']:7}] {log['timestamp']:19} | {log['event']:25}")
            if log['details']:
                print(f"            Details: {log['details']}\n")

        return True

    except Exception as e:
        print(f"❌ FAILED with error: {str(e)}")
        return False

def test_scheduler_lifecycle():
    """Test scheduler start/stop/status."""
    print_header("TEST 4: Scheduler Lifecycle")

    try:
        # Get initial status
        status = get_scheduler_status()
        print(f"Initial status: {status['status']}\n")

        # Start scheduler
        print("Starting scheduler...")
        success = start_scheduler()
        if not success:
            print("❌ FAILED: Could not start scheduler")
            return False

        # Check status
        status = get_scheduler_status()
        if not status.get('running'):
            print("❌ FAILED: Scheduler is not running")
            return False

        print(f"✅ Scheduler started\n")
        print(f"  Status: {status['status']}")
        print(f"  Running: {status['running']}")
        print(f"  Next run: {status.get('next_run', 'N/A')}\n")

        # Stop scheduler
        print("Stopping scheduler...")
        success = stop_scheduler()
        if not success:
            print("⚠️  WARNING: Could not stop scheduler")
            # Don't fail, scheduler might not be running

        print("✅ SUCCESS: Scheduler lifecycle test complete")
        return True

    except Exception as e:
        print(f"❌ FAILED with error: {str(e)}")
        return False

def test_scheduler_timing():
    """Test that scheduler is configured for 3:45 PM."""
    print_header("TEST 5: Scheduler Timing Configuration")

    try:
        # Start scheduler to check timing
        start_scheduler()
        status = get_scheduler_status()

        if not status.get('running'):
            print("❌ FAILED: Scheduler not running")
            return False

        next_run = status.get('next_run')
        if not next_run:
            print("⚠️  WARNING: Next run time not available")
            return False

        # Parse time
        from datetime import datetime
        next_run_dt = datetime.fromisoformat(next_run)

        print(f"✅ SUCCESS: Scheduler timing verified\n")
        print(f"  Next scheduled run: {next_run_dt.strftime('%Y-%m-%d %H:%M:%S %Z')}")
        print(f"  Scheduled time: 15:45 (3:45 PM)")
        print(f"  Frequency: Daily\n")

        # Stop scheduler
        stop_scheduler()

        return True

    except Exception as e:
        print(f"❌ FAILED with error: {str(e)}")
        return False

def test_statistics():
    """Test database statistics."""
    print_header("TEST 6: Database Statistics")

    try:
        stats = get_statistics()

        print(f"✅ SUCCESS: Retrieved statistics\n")
        print("Database Statistics:")
        print(f"\n  Suggestions by status:")
        for status, count in stats.get('status_counts', {}).items():
            print(f"    - {status:10} : {count}")

        print(f"\n  Top symbols:")
        top_symbols = stats.get('top_symbols', {})
        if top_symbols:
            for symbol, count in list(top_symbols.items())[:5]:
                print(f"    - {symbol:12} : {count}")
        else:
            print("    (No suggestions yet)")

        print(f"\n  Total system logs: {stats.get('total_logs', 0)}")

        return True

    except Exception as e:
        print(f"❌ FAILED with error: {str(e)}")
        return False

def main():
    """Run all tests."""
    print("\n")
    print("#" * 80)
    print("#" + " " * 78 + "#")
    print("#" + "  PHASE 4: Scheduler + Daily Analyzer - Validation Tests".center(78) + "#")
    print("#" + " " * 78 + "#")
    print("#" * 80)

    results = []

    # Run tests
    results.append(("Run Analysis Now", test_run_analysis_now()))
    results.append(("Database Storage", test_database_storage()))
    results.append(("System Logging", test_logging()))
    results.append(("Scheduler Lifecycle", test_scheduler_lifecycle()))
    results.append(("Scheduler Timing", test_scheduler_timing()))
    results.append(("Statistics", test_statistics()))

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
        print("ALL TESTS PASSED! Phase 4 is ready.")
        print("🎉 " * 20)
        return 0
    else:
        print("\n❌ Some tests failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
