"""
Phase 3: Database Manager
Functions to insert, query, and update data in the database.
"""

import sqlite3
import logging
from datetime import datetime
from db_setup import get_connection, close_connection

logger = logging.getLogger(__name__)

# ============================================================================
# AI_SUGGESTIONS TABLE OPERATIONS
# ============================================================================

def insert_suggestion(symbol: str, action: str, entry_price: float,
                     target: float, stop_loss: float,
                     trend_analysis: str, rule_triggered: str,
                     notes: str = None) -> int:
    """
    Insert a new trading suggestion into the database.

    Args:
        symbol: Stock symbol (e.g., "INFY.NS")
        action: 'BUY', 'SELL', or 'HOLD'
        entry_price: Entry price
        target: Target price
        stop_loss: Stop-loss price
        trend_analysis: Human-readable analysis
        rule_triggered: Which rule triggered this signal
        notes: Optional notes

    Returns:
        Suggestion ID (row id) if successful, None otherwise
    """
    try:
        conn = get_connection()
        if not conn:
            return None

        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO ai_suggestions
            (symbol, action, entry_price, target, stop_loss, trend_analysis, rule_triggered, notes, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'pending')
        """, (symbol, action, entry_price, target, stop_loss, trend_analysis, rule_triggered, notes))

        conn.commit()
        suggestion_id = cursor.lastrowid

        close_connection(conn)

        logger.info(f"✓ Inserted suggestion {suggestion_id}: {symbol} {action}")
        return suggestion_id

    except sqlite3.Error as e:
        logger.error(f"Error inserting suggestion: {str(e)}")
        return None

def get_active_suggestions(symbol: str = None) -> list:
    """
    Get all active suggestions (status='pending').

    Args:
        symbol: Optional symbol filter

    Returns:
        List of suggestion dictionaries
    """
    try:
        conn = get_connection()
        if not conn:
            return []

        cursor = conn.cursor()

        if symbol:
            cursor.execute("""
                SELECT * FROM ai_suggestions
                WHERE status = 'pending' AND symbol = ?
                ORDER BY timestamp DESC
            """, (symbol,))
        else:
            cursor.execute("""
                SELECT * FROM ai_suggestions
                WHERE status = 'pending'
                ORDER BY timestamp DESC
            """)

        rows = cursor.fetchall()
        close_connection(conn)

        # Convert rows to dictionaries
        suggestions = [dict(row) for row in rows] if rows else []
        logger.debug(f"Retrieved {len(suggestions)} active suggestions")

        return suggestions

    except sqlite3.Error as e:
        logger.error(f"Error retrieving active suggestions: {str(e)}")
        return []

def update_suggestion_status(suggestion_id: int, status: str, notes: str = None) -> bool:
    """
    Update suggestion status (pending -> closed/approved/rejected).

    Args:
        suggestion_id: Suggestion ID
        status: New status
        notes: Optional notes

    Returns:
        Boolean indicating success
    """
    try:
        conn = get_connection()
        if not conn:
            return False

        cursor = conn.cursor()
        cursor.execute("""
            UPDATE ai_suggestions
            SET status = ?, updated_at = CURRENT_TIMESTAMP, notes = COALESCE(?, notes)
            WHERE id = ?
        """, (status, notes, suggestion_id))

        conn.commit()
        close_connection(conn)

        logger.info(f"✓ Updated suggestion {suggestion_id} status to {status}")
        return True

    except sqlite3.Error as e:
        logger.error(f"Error updating suggestion status: {str(e)}")
        return False

def get_suggestion_history(symbol: str = None, limit: int = 100) -> list:
    """
    Get historical suggestions (closed, approved, rejected).

    Args:
        symbol: Optional symbol filter
        limit: Maximum number of results

    Returns:
        List of suggestion dictionaries
    """
    try:
        conn = get_connection()
        if not conn:
            return []

        cursor = conn.cursor()

        if symbol:
            cursor.execute("""
                SELECT * FROM ai_suggestions
                WHERE status != 'pending' AND symbol = ?
                ORDER BY timestamp DESC
                LIMIT ?
            """, (symbol, limit))
        else:
            cursor.execute("""
                SELECT * FROM ai_suggestions
                WHERE status != 'pending'
                ORDER BY timestamp DESC
                LIMIT ?
            """, (limit,))

        rows = cursor.fetchall()
        close_connection(conn)

        suggestions = [dict(row) for row in rows] if rows else []
        return suggestions

    except sqlite3.Error as e:
        logger.error(f"Error retrieving suggestion history: {str(e)}")
        return []

# ============================================================================
# SYSTEM_LOGS TABLE OPERATIONS
# ============================================================================

def log_event(event: str, level: str = 'INFO', details: str = None) -> bool:
    """
    Log a system event.

    Args:
        event: Event name
        level: Log level (INFO, WARNING, ERROR, DEBUG)
        details: Optional detailed information

    Returns:
        Boolean indicating success
    """
    try:
        conn = get_connection()
        if not conn:
            return False

        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO system_logs (event, level, details)
            VALUES (?, ?, ?)
        """, (event, level, details))

        conn.commit()
        close_connection(conn)

        logger.debug(f"Logged event: {event} [{level}]")
        return True

    except sqlite3.Error as e:
        logger.error(f"Error logging event: {str(e)}")
        return False

def get_logs(level: str = None, limit: int = 100) -> list:
    """
    Retrieve system logs.

    Args:
        level: Optional level filter
        limit: Maximum number of results

    Returns:
        List of log dictionaries
    """
    try:
        conn = get_connection()
        if not conn:
            return []

        cursor = conn.cursor()

        if level:
            cursor.execute("""
                SELECT * FROM system_logs
                WHERE level = ?
                ORDER BY timestamp DESC
                LIMIT ?
            """, (level, limit))
        else:
            cursor.execute("""
                SELECT * FROM system_logs
                ORDER BY timestamp DESC
                LIMIT ?
            """, (limit,))

        rows = cursor.fetchall()
        close_connection(conn)

        logs = [dict(row) for row in rows] if rows else []
        return logs

    except sqlite3.Error as e:
        logger.error(f"Error retrieving logs: {str(e)}")
        return []

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def get_statistics() -> dict:
    """
    Get database statistics.

    Returns:
        Dictionary with counts and metrics
    """
    try:
        conn = get_connection()
        if not conn:
            return {}

        cursor = conn.cursor()

        # Count suggestions by status
        cursor.execute("SELECT status, COUNT(*) FROM ai_suggestions GROUP BY status")
        status_counts = {row[0]: row[1] for row in cursor.fetchall()}

        # Count suggestions by symbol
        cursor.execute("SELECT symbol, COUNT(*) FROM ai_suggestions GROUP BY symbol ORDER BY COUNT(*) DESC LIMIT 10")
        top_symbols = {row[0]: row[1] for row in cursor.fetchall()}

        # Total logs
        cursor.execute("SELECT COUNT(*) FROM system_logs")
        total_logs = cursor.fetchone()[0]

        close_connection(conn)

        return {
            'status_counts': status_counts,
            'top_symbols': top_symbols,
            'total_logs': total_logs
        }

    except sqlite3.Error as e:
        logger.error(f"Error getting statistics: {str(e)}")
        return {}

def clear_old_suggestions(days: int = 30) -> int:
    """
    Delete suggestions older than N days.

    Args:
        days: Number of days to keep

    Returns:
        Number of deleted rows
    """
    try:
        conn = get_connection()
        if not conn:
            return 0

        cursor = conn.cursor()
        cursor.execute("""
            DELETE FROM ai_suggestions
            WHERE created_at < datetime('now', '-' || ? || ' days')
        """, (days,))

        conn.commit()
        deleted_count = cursor.rowcount
        close_connection(conn)

        logger.info(f"✓ Deleted {deleted_count} suggestions older than {days} days")
        return deleted_count

    except sqlite3.Error as e:
        logger.error(f"Error clearing old suggestions: {str(e)}")
        return 0

# ============================================================================
# TEST / DEMO
# ============================================================================

if __name__ == "__main__":
    """Test database operations."""
    print("\n" + "="*80)
    print("PHASE 3: Testing Database Manager")
    print("="*80 + "\n")

    # Test 1: Insert suggestion
    print("Test 1: Inserting suggestion...")
    sugg_id = insert_suggestion(
        symbol="INFY.NS",
        action="BUY",
        entry_price=1182.60,
        target=1241.73,
        stop_loss=1146.92,
        trend_analysis="RSI oversold at 28...",
        rule_triggered="Rule 1: Oversold Bounce"
    )
    if sugg_id:
        print(f"✓ Inserted suggestion {sugg_id}\n")
    else:
        print("✗ Failed to insert suggestion\n")

    # Test 2: Get active suggestions
    print("Test 2: Retrieving active suggestions...")
    suggestions = get_active_suggestions()
    print(f"✓ Retrieved {len(suggestions)} active suggestions")
    for sugg in suggestions[:2]:
        print(f"  - {sugg['symbol']}: {sugg['action']} @ ₹{sugg['entry_price']:.2f}\n")

    # Test 3: Log event
    print("Test 3: Logging events...")
    log_event("System started", "INFO", "Phase 3 test")
    print("✓ Event logged\n")

    # Test 4: Get statistics
    print("Test 4: Getting statistics...")
    stats = get_statistics()
    print(f"✓ Statistics retrieved:")
    print(f"  - Suggestions by status: {stats.get('status_counts', {})}")
    print(f"  - Top symbols: {stats.get('top_symbols', {})}")
    print(f"  - Total logs: {stats.get('total_logs', 0)}\n")

    print("="*80)
    print("Database Manager Test Complete!")
    print("="*80 + "\n")
