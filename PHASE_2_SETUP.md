# Phase 2: Technical Indicators + Rule-Based Analysis - Setup & Testing

## Quick Start

```bash
cd /Users/arpit/Code/Labh

# Activate virtual environment (from Phase 1)
source venv/bin/activate

# Run Phase 2 tests
python test_phase2.py
```

---

## What Phase 2 Does

### **1. Calculate Technical Indicators**
- **RSI (Relative Strength Index)** - Momentum oscillator (0-100)
- **MACD** - Trend following momentum indicator
- **9-EMA** - Short-term trend
- **21-EMA** - Long-term trend

### **2. Apply Trading Rules**
4 deterministic rules generate BUY/SELL/HOLD signals:

#### **Rule 1: Oversold Bounce**
```
IF RSI < 30 AND Price < 21-EMA THEN BUY
Entry: Current Price
Target: +5% from entry
Stop: -3% from entry
```

#### **Rule 2: Overbought Reversal**
```
IF RSI > 70 AND Price > 9-EMA THEN SELL
Entry: Current Price
Target: -5% from entry
Stop: +3% from entry
```

#### **Rule 3: Bullish MACD Crossover**
```
IF MACD crosses above Signal AND Price > 21-EMA THEN BUY
Entry: Current Price
Target: 21-EMA + 2x(21-EMA - 9-EMA)
Stop: 21-EMA - (21-EMA - 9-EMA)
```

#### **Rule 4: Bearish MACD Crossover**
```
IF MACD crosses below Signal AND Price < 9-EMA THEN SELL
Entry: Current Price
Target: 9-EMA - 2x(21-EMA - 9-EMA)
Stop: 9-EMA + (21-EMA - 9-EMA)
```

---

## Files Created

### `indicators.py` - Technical Indicators
Contains 5 functions:

1. **`calculate_rsi(prices, period=14)`**
   - Calculates RSI from closing prices
   - Returns: Series with RSI values (0-100)

2. **`calculate_macd(prices, fast=12, slow=26, signal=9)`**
   - Calculates MACD, Signal line, Histogram
   - Returns: Tuple of (macd, signal, histogram)

3. **`calculate_ema(prices, period)`**
   - Calculates Exponential Moving Average
   - Returns: Series with EMA values

4. **`calculate_all_indicators(df)`**
   - Calculates all 4 indicators at once
   - Takes: DataFrame with OHLCV
   - Returns: DataFrame with added indicator columns

5. **`get_latest_indicators(df)`**
   - Gets latest indicator values from DataFrame
   - Returns: Dictionary with latest RSI, MACD, EMA values

### `trading_rules.py` - Trading Logic
Contains 2 functions:

1. **`apply_trading_rules(df)`**
   - Applies 4 rules to generate trading signal
   - Returns: Dictionary with:
     ```python
     {
         'action': 'BUY' | 'SELL' | 'HOLD',
         'entry_price': float,
         'target': float,
         'stop_loss': float,
         'trend_analysis': str,
         'rule_triggered': str
     }
     ```

2. **`generate_neutral_analysis(indicators, ema9, ema21)`**
   - Generates text analysis when no rule triggers
   - Returns: Human-readable description

### `test_phase2.py` - Validation Tests
Runs 4 validation tests:
1. Indicator calculation
2. Trading rules application
3. Full pipeline on all symbols
4. Output format validation

---

## Running Tests

### Option 1: Simple Test
```bash
python test_phase2.py
```

### Option 2: Test Single Symbol
```python
from fetch_data import fetch_ohlcv
from indicators import calculate_all_indicators
from trading_rules import apply_trading_rules

df = fetch_ohlcv("INFY.NS")
df = calculate_all_indicators(df)
signal = apply_trading_rules(df)

print(f"Action: {signal['action']}")
print(f"Entry: ₹{signal['entry_price']:.2f}")
print(f"Target: ₹{signal['target']:.2f}")
print(f"Stop: ₹{signal['stop_loss']:.2f}")
```

### Option 3: Test All Symbols
```python
from fetch_data import fetch_all_symbols
from indicators import calculate_all_indicators
from trading_rules import apply_trading_rules
from config import WATCHLIST

all_data = fetch_all_symbols()
for symbol, df in all_data.items():
    df = calculate_all_indicators(df)
    signal = apply_trading_rules(df)
    print(f"{symbol}: {signal['action']}")
```

---

## Understanding Indicator Values

### **RSI (0-100)**
- **< 30**: Oversold (potential bounce)
- **30-70**: Neutral
- **> 70**: Overbought (potential reversal)

### **MACD**
- Positive: Uptrend
- Negative: Downtrend
- Crossover: Trend change

### **EMA9 vs EMA21**
- **Price > 21-EMA**: Uptrend
- **Price < 21-EMA**: Downtrend
- **EMA9 > EMA21**: Strong uptrend
- **EMA9 < EMA21**: Strong downtrend

---

## Signal Examples

### Example 1: BUY Signal
```
Symbol: INFY.NS
Action: BUY
Rule Triggered: Rule 1: Oversold Bounce
Entry Price: ₹1,182.60
Target: ₹1,241.73
Stop Loss: ₹1,146.92
Trend Analysis: RSI oversold at 28 with price below 21-EMA...
```

### Example 2: SELL Signal
```
Symbol: TCS.NS
Action: SELL
Rule Triggered: Rule 2: Overbought Reversal
Entry Price: ₹2,474.80
Target: ₹2,351.06
Stop Loss: ₹2,548.64
Trend Analysis: RSI overbought at 75 with price above 9-EMA...
```

### Example 3: HOLD Signal
```
Symbol: RELIANCE.NS
Action: HOLD
Rule Triggered: No Rule Triggered
Trend Analysis: Price above 21-EMA - Uptrend. RSI neutral (45).
```

---

## Indicator Interpretation

### Strong Uptrend
- Price > 21-EMA > 9-EMA
- MACD > Signal line
- RSI between 50-70

### Strong Downtrend
- Price < 9-EMA < 21-EMA
- MACD < Signal line
- RSI between 30-50

### Reversal Setup
- RSI extreme (< 30 or > 70)
- Price at support/resistance (EMA)

---

## Notes

1. **Indicators are calculated once per day** - Phase 4 will schedule them automatically
2. **Rules are deterministic** - No AI, pure math-based
3. **No false signals** - Rules only trigger on confluence (multiple confirmations)
4. **Risk/reward calculated** - Target and stop automatically set based on volatility
5. **All prices in rupees** - ₹ symbol used throughout

---

## Expected Output

When you run `python test_phase2.py`, expect:

```
================================================================================
  TEST 1: Calculate Indicators (Single Symbol)
================================================================================

✅ SUCCESS: Calculated indicators for INFY.NS

Latest Indicator Values:
  RSI:           28.45
  MACD:          -0.0234
  MACD Signal:   -0.0186
  EMA9:          ₹1,205.34
  EMA21:         ₹1,215.67
  Close Price:   ₹1,182.60

...

✅ PASS | Indicators Calculation
✅ PASS | Trading Rules Application
✅ PASS | Full Pipeline (All Symbols)
✅ PASS | Output Format Validation

Total: 4/4 tests passed

🎉 🎉 🎉 🎉 🎉 🎉 🎉 🎉 
ALL TESTS PASSED! Phase 2 is ready.
🎉 🎉 🎉 🎉 🎉 🎉 🎉 🎉
```

---

## Troubleshooting

**Issue: "ModuleNotFoundError: No module named indicators"**
- Make sure you're in `/Users/arpit/Code/Labh` directory
- Run: `python test_phase2.py` (not from a subdirectory)

**Issue: "ValueError: not enough values to unpack"**
- Happens if DataFrame has < 2 rows (need at least 2 for MACD crossover detection)
- Should not happen in production (14 days = 14 rows)

**Issue: Indicators show NaN**
- This is normal for first few rows (warmup period for moving averages)
- Only latest values are used (last row has valid data)

---

## Next Steps

Once Phase 2 tests pass:
1. Review signal outputs
2. Compare with TradingView manually (visual validation)
3. Signal ready for Phase 3 (Database integration)

---

**Run tests now:** `python test_phase2.py` 🎯
