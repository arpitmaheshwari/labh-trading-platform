# Phase 7: Cloud Deployment on Render (Free Tier)

## Quick Start

```bash
# 1. Push code to GitHub
git add .
git commit -m "Ready for cloud deployment"
git push origin main

# 2. Go to https://render.com
# 3. Connect GitHub account
# 4. Create new Web Service
# 5. Select your repository
# 6. Configure (see below)
# 7. Deploy!

# App will be available at: https://labh-trading.onrender.com
```

---

## Why Render?

✅ **Free Tier:**
- 750 compute hours/month (enough for 24/7 → ~744 hours)
- PostgreSQL database (optional, we use SQLite)
- No credit card required for free tier
- Automatic SSL/HTTPS

✅ **Scheduled Jobs:**
- APScheduler inside the Streamlit app
- Runs daily at 3:45 PM IST (configurable)

✅ **Easy GitHub Integration:**
- Auto-redeploy on every push
- No manual deployment steps

---

## Deployment Steps

### Step 1: Prepare Your GitHub Repository

```bash
cd /Users/arpit/Code/Labh

# Make sure everything is committed
git status

# Add any new files
git add -A

# Commit
git commit -m "Phase 7: Ready for cloud deployment"

# Push to GitHub
git push origin main
```

### Step 2: Create Render Account

1. Go to [https://render.com](https://render.com)
2. Sign up with GitHub
3. Authorize Render to access your GitHub account

### Step 3: Create Web Service

1. Click **"Create +"** → **"Web Service"**
2. Select your **trading-platform** repository
3. Click **"Connect"**

### Step 4: Configure Web Service

**Basic Settings:**
- **Name:** `labh-trading` (or any name you prefer)
- **Environment:** Python 3.11
- **Region:** Choose closest region (e.g., Singapore for India)
- **Plan:** Free

**Build & Deploy:**
- **Build Command:** 
  ```
  pip install --upgrade pip && pip install -r requirements.txt
  ```
- **Start Command:** 
  ```
  streamlit run app.py --server.port=$PORT --server.address=0.0.0.0
  ```

### Step 5: Add Environment Variables

Click **"Environment"** and add these variables:

| Key | Value | Type |
|-----|-------|------|
| `EMAIL_SENDER` | your-email@gmail.com | Regular |
| `EMAIL_APP_PASSWORD` | your-16-char-app-password | Secret |
| `EMAIL_RECIPIENT` | your-email@gmail.com | Regular |
| `SMTP_SERVER` | smtp.gmail.com | Regular |
| `SMTP_PORT` | 587 | Regular |
| `TIMEZONE` | Asia/Kolkata | Regular |

**To create an App Password (Gmail):**
1. Go to [https://myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)
2. Select App: **Mail**
3. Select Device: **Windows/Mac/Linux**
4. Generate 16-character password
5. Copy and paste into `EMAIL_APP_PASSWORD`

### Step 6: Deploy

1. Click **"Create Web Service"**
2. Render will automatically:
   - Clone your GitHub repository
   - Install dependencies from `requirements.txt`
   - Start the Streamlit app
   - Assign a public URL

3. Wait for deployment (2-3 minutes)
4. Once "Deploy successful", your app is live!

**Your URL:** `https://labh-trading.onrender.com`

---

## Verification Checklist

After deployment:

- [ ] Access app at `https://labh-trading.onrender.com`
- [ ] Dashboard loads without errors
- [ ] Can navigate all 5 tabs
- [ ] "Run Analysis Now" button works
- [ ] Database queries return data
- [ ] Logs appear in "Settings" tab
- [ ] Email test works (if configured)

---

## How Scheduled Jobs Work

The APScheduler runs **inside** the Streamlit app:

1. App starts on Render
2. `scheduler.start_scheduler()` begins
3. Daily job registered for 15:45 (3:45 PM) IST
4. Every day at 15:45, `run_daily_analysis()` executes
5. Results stored in SQLite database
6. Streamlit dashboard shows new signals

**Note:** Render's free tier may spin down after 15 minutes of inactivity. If this happens:
- Scheduled job stops
- App sleeps
- Jobs won't run at their scheduled time

**Solution:** Keep-alive ping from external monitor (Phase 9, optional)

---

## Auto-Redeploy on GitHub Push

Render automatically redeploys when you push to GitHub:

```bash
# Make a change
echo "# Updated" >> README.md

# Commit and push
git add README.md
git commit -m "Update readme"
git push origin main

# Render automatically:
# 1. Detects new commit
# 2. Rebuilds environment
# 3. Redeploys app (5-10 minutes)
# 4. App stays online (no downtime)
```

---

## Troubleshooting

### App Won't Start

1. Check **Logs** in Render dashboard
2. Look for `ModuleNotFoundError` - missing dependency
3. Add to `requirements.txt` and redeploy

### Database Errors

1. Check file permissions (SQLite needs write access)
2. Render uses ephemeral filesystem - database resets on redeploy
3. **Solution:** Use PostgreSQL instead (Phase 9)

### Email Not Working

1. Check if `EMAIL_SENDER` and `EMAIL_APP_PASSWORD` are set
2. Verify Gmail App Password (not regular password)
3. Check logs for SMTP errors
4. Test locally first: `python3 email_notifier.py`

### Scheduled Jobs Not Running

1. Check if `scheduler.py` imports correctly
2. Verify APScheduler is in `requirements.txt`
3. Check Render logs for scheduler errors
4. **Note:** Free tier may spin down app (see above)

---

## Cost Breakdown

| Component | Cost |
|-----------|------|
| Render Web Service (free tier) | $0/month |
| Database (SQLite, file-based) | $0/month |
| Email (SMTP) | $0/month |
| **Total** | **$0/month** ✅ |

---

## Next Steps

### Immediate:
1. ✅ Deploy to Render
2. ✅ Verify app works online
3. ✅ Test daily analysis at 3:45 PM

### Optional (Phase 8):
- Add PostgreSQL for persistent database
- Add portfolio tracking
- Add P&L calculations

### Optional (Phase 9):
- Add keep-alive monitor (prevent spin-down)
- Add Telegram alerts (instead of email)
- Add webhook for external signals

---

## Useful Render Commands

View logs in terminal:
```bash
# Install Render CLI
npm install -g @render-com/render-cli

# Login
render login

# View logs
render logs labh-trading --follow
```

---

## Deployment Checklist

Before deploying:

- [ ] All code committed to GitHub
- [ ] `requirements.txt` updated with all packages
- [ ] `.env` file NOT committed (use Render's environment variables)
- [ ] `.gitignore` excludes sensitive files
- [ ] `Procfile` exists and is correct
- [ ] Email credentials prepared (Gmail App Password)

---

## Important Notes

1. **Free Tier Limits:**
   - 750 compute hours/month (enough for 24/7)
   - Spins down after 15 minutes of inactivity
   - No guaranteed uptime SLA

2. **Database Persistence:**
   - SQLite database file stored in app
   - Ephemeral filesystem = database resets on redeploy
   - Workaround: Use PostgreSQL (free in Render)

3. **Scheduled Jobs:**
   - APScheduler works inside app
   - If app spins down, jobs don't run
   - Solution: External cron service (Phase 9)

4. **Security:**
   - Use "Secret" environment variables for sensitive data
   - Keep `EMAIL_APP_PASSWORD` secret
   - Never commit `.env` file

---

## Support

- **Render Docs:** https://render.com/docs
- **Render Support:** https://render.com/support
- **GitHub Issues:** Add troubleshooting here

---

**Deployed on:** 2026-05-02
**Last Updated:** 2026-05-02
