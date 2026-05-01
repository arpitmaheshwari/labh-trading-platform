# 🚀 Quick Start - Phase 1

## Setup (2 minutes)

```bash
cd /Users/arpit/Code/Labh

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Run Tests (1 minute)

```bash
python test_phase1.py
```

**Expected output:**
```
================================================================================
  PHASE 1: yfinance Data Layer - Validation Tests
================================================================================

TEST 1: Fetch Single Symbol (INFY.NS)
✅ SUCCESS: Fetched 14 candles
...

TEST SUMMARY
  ✅ PASS | Single Symbol Fetch
  ✅ PASS | All Symbols Fetch
  ✅ PASS | Latest Prices

Total: 3/3 tests passed

🎉 🎉 🎉 🎉 🎉 🎉 🎉 🎉 🎉 🎉 🎉 🎉 🎉 🎉 🎉 🎉 🎉 🎉 🎉 🎉
ALL TESTS PASSED! Phase 1 is ready.
🎉 🎉 🎉 🎉 🎉 🎉 🎉 🎉 🎉 🎉 🎉 🎉 🎉 🎉 🎉 🎉 🎉 🎉 🎉 🎉
```

## Customize Your Watchlist

Edit `config.py`:

```python
WATCHLIST = [
    "INFY.NS",      # Add your symbols here
    "TCS.NS",
    "RELIANCE.NS",
    # ... add more
]
```

Then re-run tests:
```bash
python test_phase1.py
```

---

## Files in Phase 1

| File | Purpose |
|------|---------|
| `config.py` | Configuration: watchlist, settings, parameters |
| `fetch_data.py` | Fetch data from yfinance (3 functions) |
| `test_phase1.py` | Validation tests |
| `PHASE_1_SETUP.md` | Detailed setup guide |

---

## What Phase 1 Does

✅ Fetches 14 days of historical OHLCV data  
✅ Gets latest prices for symbols  
✅ Works behind corporate firewall (no OAuth)  
✅ Completely free (yfinance)  
✅ No authentication needed  

---

## Next Steps

Once all tests pass ✅:
1. Review the data format
2. Confirm data looks reasonable
3. Signal ready for **Phase 2: Technical Indicators + Rule-Based Analysis**

---

## Troubleshooting

**"No module named yfinance"**
```bash
# Make sure venv is activated and dependencies installed
source venv/bin/activate
pip install -r requirements.txt
```

**"No data returned"**
- Check symbol format (NSE: `.NS`, BSE: `.BO`)
- Check internet connection
- Try a different symbol

---

**Ready? Run:** `python test_phase1.py` 🎯
