"""
Configuration File
Define your watchlist, settings, and trading parameters here.
"""

# ============================================================================
# WATCHLIST: Symbols to analyze
# ============================================================================
# Format: "SYMBOL.NS" for NSE, "SYMBOL.BO" for BSE
# Example: INFY.NS, TCS.NS, RELIANCE.NS, HDFC.NS, etc.

WATCHLIST = [
    "INFY.NS",      # Infosys
    "TCS.NS",       # Tata Consultancy Services
    "RELIANCE.NS",  # Reliance Industries
    "WIPRO.NS",     # Wipro
    "HCLTECH.NS",   # HCL Technologies
]

# ============================================================================
# TRADING RULES PARAMETERS
# ============================================================================

# RSI Settings
RSI_PERIOD = 14
RSI_OVERSOLD = 30      # Buy signal when RSI < 30
RSI_OVERBOUGHT = 70    # Sell signal when RSI > 70

# Moving Averages
EMA_9_PERIOD = 9
EMA_21_PERIOD = 21

# MACD Settings
MACD_FAST = 12
MACD_SLOW = 26
MACD_SIGNAL = 9

# ============================================================================
# POSITION SIZING & RISK MANAGEMENT
# ============================================================================

TOTAL_CAPITAL = 100000      # Total capital in rupees
RISK_PERCENT = 0.02         # Risk 2% per trade
PROFIT_TARGET_PERCENT = 0.05  # 5% profit target (default)
STOP_LOSS_PERCENT = 0.03    # 3% stop loss (default)

# ============================================================================
# DATA FETCHING
# ============================================================================

DAYS_HISTORY = 14           # Fetch 14 days of historical data
DATA_INTERVAL = "1d"        # Daily candles

# ============================================================================
# CLOUD SCHEDULER
# ============================================================================

ANALYSIS_TIME = "15:45"     # Run analysis at 3:45 PM (after market close)
                            # NSE closes at 3:30 PM IST

TIMEZONE = "Asia/Kolkata"   # Indian Standard Time

# ============================================================================
# DATABASE
# ============================================================================

DATABASE_PATH = "database.db"

# ============================================================================
# LOGGING
# ============================================================================

LOG_LEVEL = "INFO"  # INFO, DEBUG, WARNING, ERROR
LOG_FILE = "trading_bot.log"
