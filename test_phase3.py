"""
Phase 3 Testing Script
Validate database setup and operations.
"""

import sys
import os
from db_setup import init_database, verify_database, get_schema_info
from db_manager import (
    insert_suggestion, get_active_suggestions, update_suggestion_status,
    get_suggestion_history, log_event, get_logs, get_statistics
)
from config import DATABASE_PATH

def print_header(text):
    """Print a formatted header."""
    print(f"\n{'='*80}")
    print(f"  {text}")
    print(f"{'='*80}\n")

def test_database_initialization():
    """Test database initialization."""
    print_header("TEST 1: Database Initialization")

    try:
        # Initialize database
        success = init_database()
        if not success:
            print("❌ FAILED: Database initialization failed")
            return False

        # Check if database file exists
        if not os.path.exists(DATABASE_PATH):
            print(f"❌ FAILED: Database file not created at {DATABASE_PATH}")
            return False

        print(f"✅ SUCCESS: Database initialized at {DATABASE_PATH}\n")
        print(f"File size: {os.path.getsize(DATABASE_PATH)} bytes")
        return True

    except Exception as e:
        print(f"❌ FAILED with error: {str(e)}")
        return False

def test_database_schema():
    """Test database schema verification."""
    print_header("TEST 2: Database Schema Verification")

    try:
        # Verify database
        valid = verify_database()
        if not valid:
            print("❌ FAILED: Database schema is invalid")
            return False

        # Get schema info
        schema = get_schema_info()

        required_tables = {'ai_suggestions', 'system_logs', 'positions'}
        # Filter out system tables (sqlite_sequence is created automatically by SQLite)
        actual_tables = set(t for t in schema.keys() if not t.startswith('sqlite_'))

        if required_tables != actual_tables:
            print(f"❌ FAILED: Missing tables")
            print(f"  Expected: {required_tables}")
            print(f"  Got: {actual_tables}")
            return False

        print("✅ SUCCESS: Database schema is valid\n")
        print("Tables and columns:")
        for table, columns in schema.items():
            print(f"\n  {table}:")
            for col in columns:
                print(f"    - {col}")

        return True

    except Exception as e:
        print(f"❌ FAILED with error: {str(e)}")
        return False

def test_insert_suggestions():
    """Test inserting trading suggestions."""
    print_header("TEST 3: Insert Trading Suggestions")

    try:
        # Insert test suggestions
        sugg1 = insert_suggestion(
            symbol="INFY.NS",
            action="BUY",
            entry_price=1182.60,
            target=1241.73,
            stop_loss=1146.92,
            trend_analysis="RSI oversold at 28 with price below 21-EMA",
            rule_triggered="Rule 1: Oversold Bounce"
        )

        sugg2 = insert_suggestion(
            symbol="TCS.NS",
            action="SELL",
            entry_price=2474.80,
            target=2351.06,
            stop_loss=2548.64,
            trend_analysis="RSI overbought at 75 with price above 9-EMA",
            rule_triggered="Rule 2: Overbought Reversal"
        )

        sugg3 = insert_suggestion(
            symbol="RELIANCE.NS",
            action="HOLD",
            entry_price=1436.00,
            target=None,
            stop_loss=None,
            trend_analysis="Price above 21-EMA. RSI neutral.",
            rule_triggered="No Rule Triggered"
        )

        if not all([sugg1, sugg2, sugg3]):
            print("❌ FAILED: Could not insert all suggestions")
            return False

        print(f"✅ SUCCESS: Inserted {3} suggestions\n")
        print(f"  Suggestion 1 ID: {sugg1} (INFY.NS - BUY)")
        print(f"  Suggestion 2 ID: {sugg2} (TCS.NS - SELL)")
        print(f"  Suggestion 3 ID: {sugg3} (RELIANCE.NS - HOLD)")

        return True

    except Exception as e:
        print(f"❌ FAILED with error: {str(e)}")
        return False

def test_retrieve_suggestions():
    """Test retrieving suggestions."""
    print_header("TEST 4: Retrieve Suggestions")

    try:
        # Get active suggestions
        suggestions = get_active_suggestions()
        if not suggestions or len(suggestions) < 3:
            print(f"❌ FAILED: Expected 3+ suggestions, got {len(suggestions)}")
            return False

        print(f"✅ SUCCESS: Retrieved {len(suggestions)} active suggestions\n")
        print("Active Suggestions:")
        for sugg in suggestions:
            status_emoji = "✅" if sugg['action'] == 'BUY' else "❌" if sugg['action'] == 'SELL' else "⏸️ "
            print(f"  {status_emoji} {sugg['symbol']:12} | {sugg['action']:6} @ ₹{sugg['entry_price']:8.2f}")

        return True

    except Exception as e:
        print(f"❌ FAILED with error: {str(e)}")
        return False

def test_update_status():
    """Test updating suggestion status."""
    print_header("TEST 5: Update Suggestion Status")

    try:
        # Get first active suggestion
        suggestions = get_active_suggestions()
        if not suggestions:
            print("❌ FAILED: No active suggestions to update")
            return False

        sugg_id = suggestions[0]['id']

        # Update status
        success = update_suggestion_status(sugg_id, 'closed', 'Target hit')
        if not success:
            print("❌ FAILED: Could not update status")
            return False

        # Verify update
        closed = get_suggestion_history(limit=1)
        if not closed or closed[0]['id'] != sugg_id:
            print("❌ FAILED: Status update not verified")
            return False

        print(f"✅ SUCCESS: Updated suggestion {sugg_id} to 'closed'\n")
        print(f"Updated suggestion: {closed[0]['symbol']} - {closed[0]['action']}")
        print(f"Status: {closed[0]['status']}")

        return True

    except Exception as e:
        print(f"❌ FAILED with error: {str(e)}")
        return False

def test_logging():
    """Test system logging."""
    print_header("TEST 6: System Logging")

    try:
        # Log events
        log_event("Test event", "INFO", "This is a test")
        log_event("Test warning", "WARNING", "This is a warning")
        log_event("Test error", "ERROR", "This is an error")

        # Retrieve logs
        logs = get_logs(limit=10)
        if not logs or len(logs) < 3:
            print(f"❌ FAILED: Expected 3+ logs, got {len(logs)}")
            return False

        print(f"✅ SUCCESS: Logged and retrieved {len(logs)} events\n")
        print("Recent Logs:")
        for log in logs[:3]:
            print(f"  [{log['level']:7}] {log['event']:20} - {log['details']}")

        return True

    except Exception as e:
        print(f"❌ FAILED with error: {str(e)}")
        return False

def test_statistics():
    """Test statistics function."""
    print_header("TEST 7: Database Statistics")

    try:
        # Get statistics
        stats = get_statistics()

        print(f"✅ SUCCESS: Retrieved statistics\n")
        print("Statistics:")
        print(f"  Suggestions by status:")
        for status, count in stats.get('status_counts', {}).items():
            print(f"    - {status:10} : {count}")

        print(f"\n  Top symbols:")
        for symbol, count in list(stats.get('top_symbols', {}).items())[:5]:
            print(f"    - {symbol:12} : {count}")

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
    print("#" + "  PHASE 3: SQLite Database Setup - Validation Tests".center(78) + "#")
    print("#" + " " * 78 + "#")
    print("#" * 80)

    results = []

    # Run tests
    results.append(("Database Initialization", test_database_initialization()))
    results.append(("Database Schema", test_database_schema()))
    results.append(("Insert Suggestions", test_insert_suggestions()))
    results.append(("Retrieve Suggestions", test_retrieve_suggestions()))
    results.append(("Update Status", test_update_status()))
    results.append(("System Logging", test_logging()))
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
        print("ALL TESTS PASSED! Phase 3 is ready.")
        print("🎉 " * 20)
        return 0
    else:
        print("\n❌ Some tests failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
