# Phase 1: yfinance Data Layer - Setup & Testing

## Quick Start (5 minutes)

### Step 1: Install Dependencies

```bash
cd /Users/arpit/Code/Labh

# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Test Data Fetching

```bash
# Run the test
python fetch_data.py
```

**Expected Output:**
```
================================================================================
PHASE 1: Testing yfinance Data Fetching
================================================================================

TEST 1: Fetching single symbol (INFY.NS)...
Downloading data for INFY.NS:
  ✓ Successfully fetched 14 candles for INFY.NS

================================================================================
Symbol: INFY.NS
================================================================================
        Date      Open      High       Low     Close      Volume
0  2026-04-17  2145.00  2155.50  2140.00  2150.25  1250000.0
1  2026-04-18  2150.00  2165.00  2148.00  2160.00  1300000.0
... (more rows)

✓ SUCCESS: Fetched 14 rows
================================================================================
```

---

## Files Created

### `config.py` - Configuration File
- Define your **watchlist** of symbols
- Set **trading parameters** (RSI periods, EMA periods, etc.)
- Configure **risk management** rules
- All in one place, easy to modify

**Current Watchlist:**
```python
WATCHLIST = [
    "INFY.NS",      # Infosys
    "TCS.NS",       # TCS
    "RELIANCE.NS",  # Reliance
    "HDFC.NS",      # HDFC Bank
    "WIPRO.NS",     # Wipro
]
```

You can add/remove symbols here anytime.

### `fetch_data.py` - Data Fetching Module
Contains three main functions:

1. **`fetch_ohlcv(symbol, days=14)`**
   - Fetch 14 days of OHLCV for a symbol
   - Returns Pandas DataFrame
   - Example: `df = fetch_ohlcv("INFY.NS")`

2. **`fetch_all_symbols(watchlist)`**
   - Fetch data for all symbols in watchlist
   - Returns dictionary of DataFrames
   - Example: `all_data = fetch_all_symbols()`

3. **`get_latest_price(symbol)`**
   - Get current price + open/high/low/volume
   - Returns dictionary with latest market data
   - Example: `price = get_latest_price("INFY.NS")`

---

## Understanding the Data

### Downloaded Data Structure

Each symbol gets a DataFrame with these columns:
```
Date       Open      High       Low      Close       Volume
2026-04-17  2145.00  2155.50  2140.00  2150.25  1250000.0
2026-04-18  2150.00  2165.00  2148.00  2160.00  1300000.0
2026-04-19  2160.00  2180.00  2155.00  2175.50  1400000.0
```

- **Open:** Opening price
- **High:** Highest price of the day
- **Low:** Lowest price of the day
- **Close:** Closing price (most important)
- **Volume:** Trading volume in shares

---

## Manual Testing

### Test 1: Fetch Single Symbol

```python
from fetch_data import fetch_ohlcv

# Fetch 14 days of INFY data
df = fetch_ohlcv("INFY.NS")

# Display the data
print(df)

# Check specific columns
print(df['Close'])  # Closing prices
print(df['Volume']) # Trading volumes

# Get latest close price
latest_close = df['Close'].iloc[-1]
print(f"Latest INFY close: ₹{latest_close}")
```

### Test 2: Fetch All Symbols

```python
from fetch_data import fetch_all_symbols
from config import WATCHLIST

# Fetch data for all configured symbols
all_data = fetch_all_symbols()

# Iterate through results
for symbol, df in all_data.items():
    print(f"{symbol}: {len(df)} candles, Latest Close: ₹{df['Close'].iloc[-1]}")
```

### Test 3: Get Latest Prices

```python
from fetch_data import get_latest_price

# Get current price
price_info = get_latest_price("INFY.NS")

print(f"Symbol: {price_info['symbol']}")
print(f"Current Price: ₹{price_info['price']}")
print(f"Open: ₹{price_info['open']}")
print(f"High: ₹{price_info['high']}")
print(f"Low: ₹{price_info['low']}")
print(f"Volume: {price_info['volume']:,}")
```

---

## Common Issues & Fixes

### Issue: "No module named yfinance"
**Solution:** Make sure you activated the virtual environment and installed requirements
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Issue: "No data returned for INFY.NS"
**Solution:** Check if:
- Symbol is correct (NSE stocks end in `.NS`, BSE in `.BO`)
- Internet connection is working (yfinance fetches from Yahoo Finance)
- Symbol is a valid Indian stock

### Issue: "ImportError: cannot import name fetch_ohlcv"
**Solution:** Make sure you're in the `/Users/arpit/Code/Labh` directory
```bash
cd /Users/arpit/Code/Labh
python -c "from fetch_data import fetch_ohlcv; print('✓ Import works')"
```

---

## Validation Checklist

- [ ] `python fetch_data.py` runs without errors
- [ ] Test 1: Single symbol fetches 14 candles
- [ ] Test 2: All symbols in watchlist fetch data
- [ ] Test 3: Latest prices are retrieved
- [ ] Data columns match expected (Date, Open, High, Low, Close, Volume)
- [ ] No missing candles (should be ~14 days of data)

---

## What's Next?

Once Phase 1 is validated, we move to **Phase 2: Technical Indicators + Rule-Based Analysis**

Phase 2 will:
1. Take the data from Phase 1
2. Calculate indicators (RSI, MACD, EMAs)
3. Apply trading rules
4. Generate BUY/SELL/HOLD signals

---

## Notes

- **No API Keys Needed:** yfinance is completely free and requires no authentication
- **Firewall Safe:** Works behind corporate firewalls (just HTTPS to Yahoo Finance)
- **Data Quality:** Yahoo Finance data is reliable for Indian stocks
- **Delayed Data:** yfinance data is ~20 min delayed (fine for EOD analysis)
- **Rate Limits:** yfinance doesn't have strict rate limits for personal use

---

**Status:** Phase 1 ready to test! 🚀
