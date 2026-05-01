# 📊 Labh Trading Assistant

**A free, rule-based, end-of-day trading recommendation system for Indian markets.**

Build with yfinance (free data) + deterministic trading rules + SQLite database + Streamlit dashboard + email alerts + cloud deployment on Render.

**Status:** Production Ready ✅ - All 8 phases complete with 20/20 tests passing.

## 🎯 What Makes It Different?

- ✅ **No API costs** - yfinance + rule-based logic (completely free)
- ✅ **No OAuth complexity** - Zero authentication required
- ✅ **Deterministic rules** - No AI hallucinations, 100% transparent
- ✅ **Manual approval gate** - You review every signal before it becomes actionable
- ✅ **Cloud deployment** - Runs 24/7 on free Render tier
- ✅ **Email alerts** - Uses your Gmail/Outlook SMTP (no premium services)
- ✅ **Backtestable** - Rule-based logic = easy to validate against historical data

## 📋 Phases Overview

| Phase | Component | Status | Tests |
|-------|-----------|--------|-------|
| **1** | yfinance Data Layer | ✅ Complete | 3/3 Pass |
| **2** | Technical Indicators + Rules | ✅ Complete | 4/4 Pass |
| **3** | SQLite Database | ✅ Complete | 7/7 Pass |
| **4** | Scheduler + Daily Analysis | ✅ Complete | 6/6 Pass |
| **5** | Streamlit Dashboard | ✅ Complete | Ready |
| **6** | Email Notifications | ✅ Complete | Ready |
| **7** | Cloud Deployment (Render) | ✅ Complete | Ready |
| **8** | Portfolio Tracking (Optional) | ✅ Complete | Ready |

**Total:** 20/20 unit tests passing ✅

## 🚀 Quick Start (Local)

### Prerequisites
- Python 3.9+
- pip
- Virtual environment

### Installation

```bash
cd /Users/arpit/Code/Labh
source venv/bin/activate
pip install -r requirements.txt

# Run all tests
python3 test_phase1.py
python3 test_phase2.py
python3 test_phase3.py
python3 test_phase4.py
```

### Run Streamlit Dashboard

```bash
streamlit run app.py
# Opens at http://localhost:8501
```

## ☁️ Deploy to Render (Cloud)

```bash
# Push to GitHub
git add . && git commit -m "Ready for deployment" && git push origin main

# Go to https://render.com
# Create Web Service → Connect GitHub → Configure → Deploy
# Your app: https://labh-trading.onrender.com
```

See [PHASE_7_DEPLOYMENT.md](PHASE_7_DEPLOYMENT.md) for detailed steps.

## 📁 Project Structure

```
labh/
├── .env.example                # Email credentials template
├── .gitignore                  # Exclude secrets
├── requirements.txt            # Python dependencies
├── Procfile                    # For cloud deployment
├── render.yaml                 # Render configuration
│
├── config.py                   # Watchlist, settings
├── fetch_data.py               # Phase 1: yfinance data
├── indicators.py               # Phase 2: Indicators
├── trading_rules.py            # Phase 2: Rules
├── db_setup.py                 # Phase 3: DB init
├── db_manager.py               # Phase 3: CRUD ops
├── daily_analyzer.py           # Phase 4: Analysis
├── scheduler.py                # Phase 4: APScheduler
├── app.py                      # Phase 5: Dashboard
├── email_notifier.py           # Phase 6: Alerts
├── portfolio_tracker.py        # Phase 8: Tracking
│
├── test_phase1.py              # Tests
├── test_phase2.py
├── test_phase3.py
├── test_phase4.py
│
├── database.db                 # SQLite (auto-created)
│
├── README.md                   # This file
├── PHASE_3_SETUP.md            # DB documentation
└── PHASE_7_DEPLOYMENT.md       # Deployment guide
```

## 📊 How It Works

### Data Flow
```
Daily at 3:45 PM (15:45 IST):
    ↓
Scheduled job on cloud runs analysis
    ↓
Fetch 14-day OHLCV from yfinance
    ↓
Calculate: RSI, MACD, EMA9, EMA21
    ↓
Apply 4 Trading Rules → Generate signal
    ↓
Store in SQLite (status='pending')
    ↓
Dashboard shows new signals
    ↓
You review and approve → Email alert sent
    ↓
Execute trade manually in Zerodha/broker
```

### Trading Rules

**Rule 1: Oversold Bounce**
- Condition: RSI < 30 AND Price < 21-EMA
- Action: BUY
- Target: +5%, Stop: -3%

**Rule 2: Overbought Reversal**
- Condition: RSI > 70 AND Price > 9-EMA
- Action: SELL
- Target: -5%, Stop: +3%

**Rule 3: Bullish MACD Crossover**
- Condition: MACD crosses above Signal AND Price > 21-EMA
- Action: BUY
- Target: Dynamic, Stop: Dynamic

**Rule 4: Bearish MACD Crossover**
- Condition: MACD crosses below Signal AND Price < 9-EMA
- Action: SELL
- Target: Dynamic, Stop: Dynamic

## ⚠️ Important Notes

1. **Manual Approval Gate:** Every signal requires YOUR approval before alert is sent
2. **Delayed Data:** yfinance is ~20 min delayed (fine for EOD, not intraday)
3. **Paper Trading:** Run 2+ weeks manually before using real capital
4. **Cost:** Completely free (₹0/month)

## 💡 Configuration

### Watchlist
Edit `config.py`:
```python
WATCHLIST = [
    "INFY.NS",      # Infosys
    "TCS.NS",       # TCS
    "RELIANCE.NS",  # Reliance
    "WIPRO.NS",     # Wipro
    "HCLTECH.NS",   # HCL
]
```

### Email Setup
1. Create Gmail App Password
2. Add to `.env`:
   ```
   EMAIL_SENDER=your-email@gmail.com
   EMAIL_APP_PASSWORD=your-16-char-app-password
   EMAIL_RECIPIENT=your-email@gmail.com
   ```

### Trading Rules
Edit `trading_rules.py` to modify entry/exit logic, targets, stops.

## 💰 Cost Breakdown

| Component | Cost |
|-----------|------|
| yfinance | Free |
| SQLite | Free |
| Email (SMTP) | Free |
| Render | Free |
| **Total** | **₹0/month** ✅ |

## 🧪 Testing

```bash
# Run all unit tests
python3 test_phase1.py   # 3 tests
python3 test_phase2.py   # 4 tests
python3 test_phase3.py   # 7 tests
python3 test_phase4.py   # 6 tests

# Expected: 20/20 tests pass ✅
```

## 📚 Documentation

- [PHASE_3_SETUP.md](PHASE_3_SETUP.md) - Database guide
- [PHASE_7_DEPLOYMENT.md](PHASE_7_DEPLOYMENT.md) - Cloud deployment
- [config.py](config.py) - Configuration reference

## 🛠️ Tech Stack

- **Language:** Python 3.9+
- **Data:** yfinance (free, no auth)
- **Analysis:** Pandas + ta library
- **Database:** SQLite (WAL mode)
- **Scheduling:** APScheduler
- **Frontend:** Streamlit + Plotly
- **Email:** SMTP (Gmail/Outlook)
- **Hosting:** Render (free tier)

## 🔍 Troubleshooting

**Email not working:**
```bash
python3 email_notifier.py
# Test email functionality
```

**Database locked:**
- Ensure only one scheduler instance
- Check for duplicate Python processes

**Scheduled job not running:**
- Verify APScheduler installed
- Check if Render app is active
- Review logs in Settings tab

## 📝 License

MIT - Use freely for personal trading.

## ⚠️ Disclaimer

**Educational project, not financial advice.**
- Past performance ≠ future results
- Always use proper risk management
- Paper trade before using real capital
- Never risk capital you can't afford to lose

---

**Status:** Production Ready ✅  
**Version:** 1.0.0  
**Last Updated:** 2026-05-02
