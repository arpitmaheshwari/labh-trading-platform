"""
Phase 3: SQLite Database Setup
Initialize database schema with tables and indexes.
"""

import sqlite3
import logging
from datetime import datetime
from config import DATABASE_PATH

logger = logging.getLogger(__name__)

# ============================================================================
# DATABASE INITIALIZATION
# ============================================================================

def init_database():
    """
    Initialize SQLite database with all required tables and indexes.
    Enables WAL mode for concurrent access.
    """
    try:
        # Connect to database
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()

        # Enable WAL mode for better concurrency
        cursor.execute("PRAGMA journal_mode=WAL")
        logger.info(f"✓ WAL mode enabled")

        # Create ai_suggestions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ai_suggestions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                trend_analysis TEXT,
                action TEXT NOT NULL,
                entry_price REAL NOT NULL,
                target REAL,
                stop_loss REAL,
                status TEXT DEFAULT 'pending',
                rule_triggered TEXT,
                notes TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        logger.info("✓ Created ai_suggestions table")

        # Create indexes for ai_suggestions
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_suggestions_symbol
            ON ai_suggestions(symbol)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_suggestions_status
            ON ai_suggestions(status)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_suggestions_timestamp
            ON ai_suggestions(timestamp)
        """)
        logger.info("✓ Created indexes on ai_suggestions")

        # Create system_logs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS system_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                event TEXT NOT NULL,
                level TEXT NOT NULL,
                details TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        logger.info("✓ Created system_logs table")

        # Create indexes for system_logs
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_logs_level
            ON system_logs(level)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_logs_timestamp
            ON system_logs(timestamp)
        """)
        logger.info("✓ Created indexes on system_logs")

        # Create positions table (for Phase 8)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS positions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                entry_price REAL NOT NULL,
                current_ltp REAL,
                pnl_amount REAL,
                pnl_percent REAL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        logger.info("✓ Created positions table")

        # Create indexes for positions
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_positions_symbol
            ON positions(symbol)
        """)
        logger.info("✓ Created indexes on positions")

        # Commit changes
        conn.commit()
        logger.info(f"✓ Database initialized successfully at {DATABASE_PATH}")

        conn.close()
        return True

    except sqlite3.Error as e:
        logger.error(f"✗ Database initialization failed: {str(e)}")
        return False

# ============================================================================
# CONNECTION MANAGEMENT
# ============================================================================

def get_connection():
    """
    Get a database connection with proper configuration.

    Returns:
        sqlite3.Connection object
    """
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        conn.row_factory = sqlite3.Row  # Return rows as dictionaries
        conn.execute("PRAGMA journal_mode=WAL")
        return conn
    except sqlite3.Error as e:
        logger.error(f"Failed to connect to database: {str(e)}")
        return None

def close_connection(conn):
    """Close database connection safely."""
    if conn:
        try:
            conn.close()
        except sqlite3.Error as e:
            logger.error(f"Error closing connection: {str(e)}")

# ============================================================================
# SCHEMA INFORMATION
# ============================================================================

def get_schema_info():
    """
    Get information about all tables in the database.

    Returns:
        Dictionary with table information
    """
    try:
        conn = get_connection()
        if not conn:
            return {}

        cursor = conn.cursor()

        # Get table info
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]

        schema = {}
        for table in tables:
            cursor.execute(f"PRAGMA table_info({table})")
            columns = cursor.fetchall()
            schema[table] = [col[1] for col in columns]

        close_connection(conn)
        return schema

    except sqlite3.Error as e:
        logger.error(f"Error getting schema info: {str(e)}")
        return {}

def verify_database():
    """
    Verify that database is properly initialized with all tables.

    Returns:
        Boolean indicating if database is valid
    """
    try:
        conn = get_connection()
        if not conn:
            return False

        cursor = conn.cursor()

        # Check for required tables
        cursor.execute("""
            SELECT name FROM sqlite_master
            WHERE type='table' AND name IN ('ai_suggestions', 'system_logs', 'positions')
        """)
        tables = [row[0] for row in cursor.fetchall()]

        close_connection(conn)

        required_tables = {'ai_suggestions', 'system_logs', 'positions'}
        return required_tables == set(tables)

    except sqlite3.Error as e:
        logger.error(f"Error verifying database: {str(e)}")
        return False

# ============================================================================
# TEST / DEMO
# ============================================================================

if __name__ == "__main__":
    """Test database setup."""
    print("\n" + "="*80)
    print("PHASE 3: Testing SQLite Database Setup")
    print("="*80 + "\n")

    # Initialize database
    print("Initializing database...")
    success = init_database()

    if success:
        print("\n✓ Database initialized successfully\n")

        # Verify database
        print("Verifying database...")
        valid = verify_database()
        if valid:
            print("✓ Database structure is valid\n")

            # Show schema info
            print("Database Schema:")
            schema = get_schema_info()
            for table, columns in schema.items():
                print(f"\n  Table: {table}")
                for col in columns:
                    print(f"    - {col}")
        else:
            print("✗ Database structure is invalid")
    else:
        print("\n✗ Failed to initialize database")

    print("\n" + "="*80)
    print("Database Setup Test Complete!")
    print("="*80 + "\n")
