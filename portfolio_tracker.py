"""
Phase 8 (Optional): Portfolio Tracker
Manual position tracking and P&L calculations.
"""

import sqlite3
import logging
from datetime import datetime
from db_setup import get_connection, close_connection

logger = logging.getLogger(__name__)

# ============================================================================
# PORTFOLIO OPERATIONS
# ============================================================================

def add_position(symbol: str, quantity: int, entry_price: float,
                current_ltp: float = None, notes: str = None) -> int:
    """
    Add a new position to portfolio.

    Args:
        symbol: Stock symbol (e.g., "INFY.NS")
        quantity: Number of shares
        entry_price: Entry price per share
        current_ltp: Current LTP (optional, for initial setup)
        notes: Optional notes

    Returns:
        Position ID if successful, None otherwise
    """
    try:
        conn = get_connection()
        if not conn:
            return None

        cursor = conn.cursor()

        # Calculate P&L if current_ltp provided
        pnl_amount = None
        pnl_percent = None

        if current_ltp:
            pnl_amount = (current_ltp - entry_price) * quantity
            pnl_percent = ((current_ltp - entry_price) / entry_price) * 100

        cursor.execute("""
            INSERT INTO positions
            (symbol, quantity, entry_price, current_ltp, pnl_amount, pnl_percent, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (symbol, quantity, entry_price, current_ltp, pnl_amount, pnl_percent, notes))

        conn.commit()
        position_id = cursor.lastrowid

        close_connection(conn)

        logger.info(f"✓ Added position {position_id}: {quantity}x {symbol} @ ₹{entry_price:.2f}")
        return position_id

    except sqlite3.Error as e:
        logger.error(f"Error adding position: {str(e)}")
        return None


def get_active_positions(symbol: str = None) -> list:
    """
    Get all active positions.

    Args:
        symbol: Optional symbol filter

    Returns:
        List of position dictionaries
    """
    try:
        conn = get_connection()
        if not conn:
            return []

        cursor = conn.cursor()

        if symbol:
            cursor.execute("""
                SELECT * FROM positions
                WHERE symbol = ?
                ORDER BY created_at DESC
            """, (symbol,))
        else:
            cursor.execute("""
                SELECT * FROM positions
                ORDER BY created_at DESC
            """)

        rows = cursor.fetchall()
        close_connection(conn)

        positions = [dict(row) for row in rows] if rows else []
        logger.debug(f"Retrieved {len(positions)} active positions")

        return positions

    except sqlite3.Error as e:
        logger.error(f"Error retrieving positions: {str(e)}")
        return []


def update_position_ltp(position_id: int, current_ltp: float) -> bool:
    """
    Update current LTP and recalculate P&L for a position.

    Args:
        position_id: Position ID
        current_ltp: Current price per share

    Returns:
        Boolean indicating success
    """
    try:
        conn = get_connection()
        if not conn:
            return False

        cursor = conn.cursor()

        # Get position details to calculate P&L
        cursor.execute("""
            SELECT quantity, entry_price FROM positions
            WHERE id = ?
        """, (position_id,))

        row = cursor.fetchone()
        if not row:
            logger.error(f"Position {position_id} not found")
            return False

        quantity = row['quantity']
        entry_price = row['entry_price']

        # Calculate P&L
        pnl_amount = (current_ltp - entry_price) * quantity
        pnl_percent = ((current_ltp - entry_price) / entry_price) * 100

        # Update position
        cursor.execute("""
            UPDATE positions
            SET current_ltp = ?, pnl_amount = ?, pnl_percent = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (current_ltp, pnl_amount, pnl_percent, position_id))

        conn.commit()
        close_connection(conn)

        logger.info(f"✓ Updated position {position_id}: Current LTP ₹{current_ltp:.2f}, P&L ₹{pnl_amount:.2f}")
        return True

    except sqlite3.Error as e:
        logger.error(f"Error updating position: {str(e)}")
        return False


def close_position(position_id: int, exit_price: float, notes: str = None) -> bool:
    """
    Close a position (delete from active positions).

    Args:
        position_id: Position ID
        exit_price: Exit price per share
        notes: Optional closing notes

    Returns:
        Boolean indicating success
    """
    try:
        conn = get_connection()
        if not conn:
            return False

        cursor = conn.cursor()

        # Get position for final P&L
        cursor.execute("""
            SELECT quantity, entry_price FROM positions
            WHERE id = ?
        """, (position_id,))

        row = cursor.fetchone()
        if not row:
            return False

        quantity = row['quantity']
        entry_price = row['entry_price']
        pnl_amount = (exit_price - entry_price) * quantity
        pnl_percent = ((exit_price - entry_price) / entry_price) * 100

        # Update with final values
        cursor.execute("""
            UPDATE positions
            SET current_ltp = ?, pnl_amount = ?, pnl_percent = ?, notes = COALESCE(?, notes), updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (exit_price, pnl_amount, pnl_percent, notes, position_id))

        conn.commit()
        close_connection(conn)

        logger.info(f"✓ Closed position {position_id}: P&L ₹{pnl_amount:.2f} ({pnl_percent:.2f}%)")
        return True

    except sqlite3.Error as e:
        logger.error(f"Error closing position: {str(e)}")
        return False


def get_portfolio_summary() -> dict:
    """
    Get portfolio summary: total value, P&L, win rate.

    Returns:
        Dictionary with portfolio statistics
    """
    try:
        conn = get_connection()
        if not conn:
            return {}

        cursor = conn.cursor()

        # Get all positions
        cursor.execute("""
            SELECT quantity, entry_price, current_ltp, pnl_amount, pnl_percent
            FROM positions
        """)

        positions = cursor.fetchall()
        close_connection(conn)

        if not positions:
            return {
                'total_positions': 0,
                'total_investment': 0,
                'current_value': 0,
                'total_pnl': 0,
                'total_pnl_percent': 0,
                'winning_positions': 0,
                'losing_positions': 0,
                'win_rate': 0
            }

        # Calculate metrics
        total_investment = sum(p['quantity'] * p['entry_price'] for p in positions if p['quantity'] and p['entry_price'])
        current_value = sum(p['quantity'] * p['current_ltp'] for p in positions if p['quantity'] and p['current_ltp'])
        total_pnl = sum(p['pnl_amount'] for p in positions if p['pnl_amount'])

        winning = len([p for p in positions if p['pnl_amount'] and p['pnl_amount'] > 0])
        losing = len([p for p in positions if p['pnl_amount'] and p['pnl_amount'] < 0])
        total_pos = len(positions)

        total_pnl_percent = ((current_value - total_investment) / total_investment * 100) if total_investment > 0 else 0
        win_rate = (winning / total_pos * 100) if total_pos > 0 else 0

        return {
            'total_positions': total_pos,
            'total_investment': total_investment,
            'current_value': current_value,
            'total_pnl': total_pnl,
            'total_pnl_percent': total_pnl_percent,
            'winning_positions': winning,
            'losing_positions': losing,
            'win_rate': win_rate
        }

    except sqlite3.Error as e:
        logger.error(f"Error getting portfolio summary: {str(e)}")
        return {}


def get_position_history(symbol: str = None, limit: int = 100) -> list:
    """
    Get closed positions (history).

    Args:
        symbol: Optional symbol filter
        limit: Maximum number of results

    Returns:
        List of position dictionaries
    """
    try:
        conn = get_connection()
        if not conn:
            return []

        cursor = conn.cursor()

        if symbol:
            cursor.execute("""
                SELECT * FROM positions
                WHERE symbol = ? AND current_ltp IS NOT NULL
                ORDER BY updated_at DESC
                LIMIT ?
            """, (symbol, limit))
        else:
            cursor.execute("""
                SELECT * FROM positions
                WHERE current_ltp IS NOT NULL
                ORDER BY updated_at DESC
                LIMIT ?
            """, (limit,))

        rows = cursor.fetchall()
        close_connection(conn)

        positions = [dict(row) for row in rows] if rows else []
        return positions

    except sqlite3.Error as e:
        logger.error(f"Error retrieving position history: {str(e)}")
        return []


# ============================================================================
# TEST / DEMO
# ============================================================================

if __name__ == "__main__":
    """Test portfolio tracker."""
    print("\n" + "="*80)
    print("PHASE 8: Testing Portfolio Tracker")
    print("="*80 + "\n")

    # Test 1: Add positions
    print("Test 1: Adding positions...")
    pos1 = add_position("INFY.NS", 10, 2150.00, 2200.00, "Long position based on Signal #123")
    pos2 = add_position("TCS.NS", 5, 2474.80, 2400.00, "Short position")
    print(f"✓ Added positions: {pos1}, {pos2}\n")

    # Test 2: Get active positions
    print("Test 2: Retrieving active positions...")
    positions = get_active_positions()
    print(f"✓ Retrieved {len(positions)} positions\n")
    for pos in positions:
        print(f"  {pos['symbol']:12} | Qty: {pos['quantity']:3} | Entry: ₹{pos['entry_price']:8.2f} | LTP: ₹{pos['current_ltp']:8.2f}")
        if pos['pnl_amount']:
            color = "🟢" if pos['pnl_amount'] > 0 else "🔴"
            print(f"  {color} P&L: ₹{pos['pnl_amount']:8.2f} ({pos['pnl_percent']:6.2f}%)\n")

    # Test 3: Update LTP
    print("Test 3: Updating LTP...")
    if pos1:
        success = update_position_ltp(pos1, 2250.00)
        print(f"✓ Updated position {pos1}\n")

    # Test 4: Get portfolio summary
    print("Test 4: Getting portfolio summary...")
    summary = get_portfolio_summary()
    print("✓ Portfolio Summary:")
    print(f"  Total Positions: {summary.get('total_positions', 0)}")
    print(f"  Total Investment: ₹{summary.get('total_investment', 0):.2f}")
    print(f"  Current Value: ₹{summary.get('current_value', 0):.2f}")
    print(f"  Total P&L: ₹{summary.get('total_pnl', 0):.2f}")
    print(f"  Total Return: {summary.get('total_pnl_percent', 0):.2f}%")
    print(f"  Win Rate: {summary.get('win_rate', 0):.1f}%\n")

    # Test 5: Close position
    if pos1:
        print("Test 5: Closing position...")
        success = close_position(pos1, 2300.00, "Took profit")
        print(f"✓ Closed position {pos1}\n")

    print("="*80)
    print("Portfolio Tracker Test Complete!")
    print("="*80 + "\n")
