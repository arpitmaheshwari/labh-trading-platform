# 🚀 Labh Trading Assistant - Quick Reference

**Everything you need to know on one page.**

---

## 📋 Quick Commands

### Run Locally
```bash
# Activate virtual environment
source venv/bin/activate

# Run tests (all should pass ✅)
python3 test_phase1.py test_phase2.py test_phase3.py test_phase4.py

# Start dashboard
streamlit run app.py
# Opens at: http://localhost:8501
```

### Deploy to Cloud
```bash
# Commit and push
git add . && git commit -m "Deploy" && git push origin main

# Go to https://render.com
# Create Web Service → Connect GitHub → Deploy
# Your app: https://labh-trading.onrender.com
```

---

## 🎯 How It Works (Simple)

```
Daily 3:45 PM → Analyze 5 stocks → Generate signals
         ↓
You review signals in dashboard
         ↓
Click "Approve" → Email alert sent
         ↓
Execute trade in Zerodha app
```

---

## 📊 Phases at a Glance

| Phase | What | Files | Tests |
|-------|------|-------|-------|
| 1 | Fetch data | fetch_data.py | 3/3 ✅ |
| 2 | Analyze | indicators.py, trading_rules.py | 4/4 ✅ |
| 3 | Store | db_setup.py, db_manager.py | 7/7 ✅ |
| 4 | Schedule | scheduler.py, daily_analyzer.py | 6/6 ✅ |
| 5 | Dashboard | app.py | Ready ✅ |
| 6 | Email | email_notifier.py | Ready ✅ |
| 7 | Cloud | Procfile, render.yaml | Ready ✅ |
| 8 | Portfolio | portfolio_tracker.py | Ready ✅ |

**Total: 20/20 tests passing** ✅

---

## ⚙️ Configuration

### 1. Setup Email
```bash
# Create .env file
cp .env.example .env

# Add to .env:
EMAIL_SENDER=your-email@gmail.com
EMAIL_APP_PASSWORD=your-16-char-app-password
EMAIL_RECIPIENT=your-email@gmail.com
```

**To get App Password:**
1. Go to [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)
2. Select App: Mail
3. Select Device: Windows/Mac/Linux
4. Generate → Copy 16-char password

### 2. Change Watchlist
Edit `config.py`:
```python
WATCHLIST = [
    "INFY.NS",      # Change these
    "TCS.NS",
    "RELIANCE.NS",
]
```

### 3. Modify Trading Rules
Edit `trading_rules.py` if you want different entry/exit logic.

---

## 📈 Dashboard Tabs

**Tab 1: Market Data**
- Enter any symbol (e.g., "INFY.NS")
- See 14-day chart with EMAs
- View RSI indicator
- Check MACD status

**Tab 2: AI Advisor**
- Click "Run Analysis Now" to analyze watchlist
- Review each signal with details
- See Entry/Target/Stop prices
- See Reward/Risk percentages
- Click "Approve" to send email alert

**Tab 3: Active Signals**
- Table of all pending signals
- Symbol, Action, Entry, Target, Stop
- Signal statistics

**Tab 4: History**
- Closed trades
- Win rate calculation
- Performance metrics

**Tab 5: Settings**
- Configure email
- View recent logs
- Clean up old signals

---

## 📧 Email Alerts

When you approve a signal, you get an email with:
- Symbol and Action (BUY/SELL)
- Entry Price
- Target Price (with % gain)
- Stop Loss (with % risk)
- Trend Analysis
- Rule explanation

---

## 💡 Trading Rules

**Rule 1: Oversold Bounce**
- RSI < 30 AND Price < 21-EMA
- Signal: BUY
- Target: +5%, Stop: -3%

**Rule 2: Overbought Reversal**
- RSI > 70 AND Price > 9-EMA
- Signal: SELL
- Target: -5%, Stop: +3%

**Rule 3: Bullish MACD**
- MACD crosses above Signal
- AND Price > 21-EMA
- Signal: BUY
- Target: Dynamic, Stop: Dynamic

**Rule 4: Bearish MACD**
- MACD crosses below Signal
- AND Price < 9-EMA
- Signal: SELL
- Target: Dynamic, Stop: Dynamic

---

## 🕐 Schedule

- **Daily at 3:45 PM (15:45 IST):** Automatic analysis
- **yfinance:** Uses 14-day historical data
- **Manual approval:** Every signal needs your review

---

## 💰 Cost

| What | Cost |
|------|------|
| Everything | **₹0/month** ✅ |

Seriously. No hidden charges, ever.

---

## ⚠️ Important

1. **Manual approval gate** - You review every signal
2. **Data is delayed ~20 min** - Fine for EOD, not intraday
3. **Paper trade first** - Test for 2 weeks before real money
4. **Risk management** - Always use stop losses
5. **No guarantee** - Past performance ≠ future results

---

## 🆘 Troubleshooting

### Email Not Working
```bash
python3 email_notifier.py
```
- Check .env file
- Verify Gmail App Password (not regular password)
- Check Gmail 2FA is enabled

### Scheduler Not Running
- Verify APScheduler installed
- Check logs in dashboard Settings tab
- Restart Streamlit app

### Dashboard Slow
- Close other Streamlit apps
- Check database.db size
- Restart dashboard

### Want to Add Symbols
- Edit config.py
- Push to GitHub
- Render auto-redeploys
- Done!

---

## 📚 Full Documentation

- **README.md** - Project overview
- **PHASE_3_SETUP.md** - Database details
- **PHASE_7_DEPLOYMENT.md** - Cloud deployment guide
- **COMPLETION_SUMMARY.md** - Full project status

---

## 🚀 First Time Steps

1. **Setup** (5 min)
   ```bash
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Configure** (5 min)
   - Copy .env.example → .env
   - Add email credentials
   - Edit watchlist in config.py

3. **Test** (10 min)
   ```bash
   python3 test_phase1.py
   python3 test_phase2.py
   python3 test_phase3.py
   python3 test_phase4.py
   ```

4. **Run** (2 min)
   ```bash
   streamlit run app.py
   ```

5. **Try** (5 min)
   - Go to "AI Advisor" tab
   - Click "Run Analysis Now"
   - Review signals
   - Test "Approve" button

6. **Deploy** (10 min)
   - Push to GitHub
   - Go to Render.com
   - Create Web Service
   - Done! Your cloud app is live

**Total: ~45 minutes from zero to production** ✅

---

## 📞 Common Questions

**Q: Where's my data stored?**  
A: In local SQLite database (`database.db`)

**Q: How often does it analyze?**  
A: Every day at 3:45 PM (after market closes)

**Q: Can I change the symbols?**  
A: Yes, edit `config.py` anytime

**Q: Can I change trading rules?**  
A: Yes, edit `trading_rules.py` anytime

**Q: Will it execute trades automatically?**  
A: No, every signal needs YOUR approval first

**Q: What if I don't like a signal?**  
A: Just don't approve it. No email, no action.

**Q: Is it free forever?**  
A: Yes, ₹0/month forever

**Q: Can I use real money?**  
A: Yes, after paper trading for 2+ weeks

**Q: What if it generates bad signals?**  
A: You decide what to do with each signal. You're always in control.

---

## 🎯 Success Checklist

- [x] All 20 tests passing
- [x] Local dashboard works
- [x] Email configured
- [x] Ready to deploy
- [x] Rules understood
- [x] Database working
- [x] Scheduler ready
- [x] Cloud ready

**You're 100% ready to go!** 🚀

---

**Last Updated:** 2026-05-02  
**Status:** Production Ready ✅
