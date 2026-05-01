"""
Phase 5: Streamlit Dashboard
Interactive web UI for reviewing trading signals and managing positions.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta
import logging

from fetch_data import fetch_ohlcv, get_latest_price
from indicators import calculate_all_indicators, get_latest_indicators
from db_manager import (
    get_active_suggestions, get_suggestion_history,
    update_suggestion_status, log_event, get_statistics, get_logs,
    clear_old_suggestions
)
from daily_analyzer import run_daily_analysis

# Try to import email_notifier; if not available, create a stub
try:
    from email_notifier import send_alert_email
except ImportError:
    def send_alert_email(sugg):
        """Stub function if email_notifier not yet implemented."""
        log_event(f"Would send email for {sugg['symbol']}", "INFO", "Email module not yet configured")
        return True

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============================================================================
# PAGE CONFIG
# ============================================================================

st.set_page_config(
    page_title="Labh Trading Assistant",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .signal-box {
        padding: 15px;
        border-radius: 8px;
        margin-bottom: 10px;
    }
    .buy-signal {
        background-color: #d4edda;
        border-left: 4px solid #28a745;
    }
    .sell-signal {
        background-color: #f8d7da;
        border-left: 4px solid #dc3545;
    }
    .hold-signal {
        background-color: #e2e3e5;
        border-left: 4px solid #6c757d;
    }
    .metric-card {
        padding: 15px;
        border-radius: 8px;
        background-color: #f8f9fa;
        border: 1px solid #dee2e6;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# SIDEBAR - NAVIGATION
# ============================================================================

st.sidebar.markdown("## 📊 Labh Trading Assistant")
st.sidebar.markdown("---")

app_mode = st.sidebar.radio(
    "Select Tab",
    ["📈 Market Data", "🎯 AI Advisor", "📊 Active Signals", "📋 History", "⚙️ Settings"]
)

st.sidebar.markdown("---")

# Sidebar stats
with st.sidebar:
    st.markdown("### 📈 Quick Stats")
    stats = get_statistics()

    col1, col2 = st.columns(2)
    with col1:
        pending = stats.get('status_counts', {}).get('pending', 0)
        st.metric("Pending", pending, delta=None)
    with col2:
        closed = stats.get('status_counts', {}).get('closed', 0)
        st.metric("Closed", closed, delta=None)

    buy_count = sum(1 for s in get_active_suggestions() if s.get('action') == 'BUY')
    sell_count = sum(1 for s in get_active_suggestions() if s.get('action') == 'SELL')

    col1, col2 = st.columns(2)
    with col1:
        st.metric("🟢 BUY", buy_count)
    with col2:
        st.metric("🔴 SELL", sell_count)

# ============================================================================
# TAB 1: MARKET DATA
# ============================================================================

if app_mode == "📈 Market Data":
    st.markdown("# 📈 Market Data & Technical Analysis")

    col1, col2 = st.columns([3, 1])
    with col1:
        symbol = st.text_input("Enter Stock Symbol", value="INFY.NS", help="e.g., INFY.NS, TCS.NS")
    with col2:
        st.write("")  # Spacer
        if st.button("🔄 Refresh"):
            st.rerun()

    if symbol:
        try:
            # Fetch data
            df = fetch_ohlcv(symbol, days=14)

            if df is None or df.empty:
                st.error(f"❌ No data available for {symbol}")
            else:
                # Calculate indicators
                df = calculate_all_indicators(df)

                # Get latest indicators
                latest = get_latest_indicators(df)

                # Display current price and indicators
                col1, col2, col3, col4, col5 = st.columns(5)

                with col1:
                    price = latest.get('close')
                    st.metric(
                        "Current Price",
                        f"₹{price:.2f}" if price else "N/A",
                        help="Latest closing price (delayed ~20 min)"
                    )

                with col2:
                    rsi = latest.get('rsi')
                    color = "🟢" if rsi and rsi < 30 else "🔴" if rsi and rsi > 70 else "⚪"
                    st.metric(
                        "RSI (14)",
                        f"{rsi:.1f}" if rsi else "N/A",
                        help=f"{color} <30=Oversold, >70=Overbought"
                    )

                with col3:
                    macd = latest.get('macd')
                    signal = latest.get('macd_signal')
                    status = "🟢 Bullish" if macd and signal and macd > signal else "🔴 Bearish"
                    st.metric("MACD", status, help="MACD vs Signal Line")

                with col4:
                    ema9 = latest.get('ema9')
                    ema21 = latest.get('ema21')
                    close = latest.get('close')
                    if close and ema21:
                        trend = "Above" if close > ema21 else "Below"
                        color = "🟢" if trend == "Above" else "🔴"
                        st.metric("EMA Trend", f"{color} {trend} 21-EMA")

                with col5:
                    data_points = len(df)
                    st.metric("Data Points", data_points, help="14-day candles")

                # Volume metrics row
                st.markdown("### 📊 Volume Analysis")
                vol_col1, vol_col2, vol_col3, vol_col4 = st.columns(4)

                with vol_col1:
                    volume = latest.get('volume')
                    st.metric(
                        "Current Volume",
                        f"{volume:,.0f}" if volume else "N/A",
                        help="Today's trading volume"
                    )

                with vol_col2:
                    avg_volume = latest.get('avg_volume')
                    st.metric(
                        "20-Day Avg Volume",
                        f"{avg_volume:,.0f}" if avg_volume else "N/A",
                        help="Average volume over 20 days"
                    )

                with vol_col3:
                    volume_ratio = latest.get('volume_ratio')
                    if volume_ratio:
                        ratio_pct = (volume_ratio - 1) * 100
                        color_emoji = "🟢" if volume_ratio > 1.2 else "🟡" if volume_ratio > 0.8 else "🔴"
                        st.metric(
                            "Volume Ratio",
                            f"{color_emoji} {volume_ratio:.2f}x",
                            help=f"Current vol / 20-day avg ({ratio_pct:+.1f}%)"
                        )
                    else:
                        st.metric("Volume Ratio", "N/A")

                with vol_col4:
                    obv = latest.get('obv')
                    obv_status = "🟢 Rising" if obv and len(df) > 1 else "🔴 Falling" if obv and len(df) > 1 else "⚪ Neutral"
                    if len(df) > 1:
                        prev_obv = float(df.iloc[-2]['OBV']) if 'OBV' in df.columns else None
                        if prev_obv and obv:
                            obv_status = "🟢 Rising" if obv > prev_obv else "🔴 Falling"
                    st.metric("OBV Status", obv_status, help="On-Balance Volume direction")

                # Chart
                st.markdown("### 14-Day Price Chart with Indicators")

                fig = go.Figure()

                # Candlestick
                fig.add_trace(go.Candlestick(
                    x=df.index,
                    open=df['Open'],
                    high=df['High'],
                    low=df['Low'],
                    close=df['Close'],
                    name='OHLC',
                    increasing_line_color='green',
                    decreasing_line_color='red'
                ))

                # EMAs
                if 'EMA9' in df.columns:
                    fig.add_trace(go.Scatter(
                        x=df.index,
                        y=df['EMA9'],
                        name='9-EMA',
                        line=dict(color='orange', width=1)
                    ))

                if 'EMA21' in df.columns:
                    fig.add_trace(go.Scatter(
                        x=df.index,
                        y=df['EMA21'],
                        name='21-EMA',
                        line=dict(color='blue', width=1)
                    ))

                fig.update_layout(
                    title=f"{symbol} - 14-Day Price Action",
                    yaxis_title='Price (₹)',
                    xaxis_title='Date',
                    template='plotly_white',
                    height=500,
                    hovermode='x unified'
                )

                st.plotly_chart(fig, use_container_width=True)

                # RSI Chart
                st.markdown("### RSI (14-Period)")

                fig_rsi = go.Figure()

                if 'RSI' in df.columns:
                    fig_rsi.add_trace(go.Scatter(
                        x=df.index,
                        y=df['RSI'],
                        name='RSI',
                        line=dict(color='purple', width=2),
                        fill='tozeroy'
                    ))

                # Add overbought/oversold lines
                fig_rsi.add_hline(y=70, line_dash="dash", line_color="red", annotation_text="Overbought (70)")
                fig_rsi.add_hline(y=30, line_dash="dash", line_color="green", annotation_text="Oversold (30)")

                fig_rsi.update_layout(
                    title="RSI Indicator",
                    yaxis_title='RSI Value',
                    xaxis_title='Date',
                    template='plotly_white',
                    height=300,
                    hovermode='x unified'
                )

                st.plotly_chart(fig_rsi, use_container_width=True)

        except Exception as e:
            st.error(f"❌ Error fetching data: {str(e)}")
            logger.error(f"Error in Market Data tab: {str(e)}")

# ============================================================================
# TAB 2: AI ADVISOR
# ============================================================================

elif app_mode == "🎯 AI Advisor":
    st.markdown("# 🎯 AI Advisor - Trading Signals")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("▶️ Run Analysis Now", key="run_analysis"):
            with st.spinner("Running daily analysis... (30-60 seconds)"):
                try:
                    results = run_daily_analysis()
                    st.success("✅ Analysis completed!")

                    # Show summary
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Total Analyzed", results.get('total', 0))
                    with col2:
                        st.metric("🟢 BUY", results.get('buy_signals', 0))
                    with col3:
                        st.metric("🔴 SELL", results.get('sell_signals', 0))
                    with col4:
                        st.metric("⚪ HOLD", results.get('hold', 0))

                except Exception as e:
                    st.error(f"❌ Analysis failed: {str(e)}")
                    logger.error(f"Error running analysis: {str(e)}")

    with col2:
        st.write("")  # Spacer

    with col3:
        st.write("")  # Spacer

    st.markdown("---")

    # Get active suggestions
    suggestions = get_active_suggestions()

    if not suggestions:
        st.info("💡 No active signals. Click 'Run Analysis Now' to generate recommendations.")
    else:
        st.markdown(f"### 📌 Active Signals ({len(suggestions)})")

        # Separate by action
        buy_signals = [s for s in suggestions if s.get('action') == 'BUY']
        sell_signals = [s for s in suggestions if s.get('action') == 'SELL']

        # BUY Signals
        if buy_signals:
            st.markdown("#### 🟢 BUY Signals")
            for sugg in buy_signals:
                with st.container():
                    col1, col2, col3, col4 = st.columns([2, 1, 1, 1])

                    with col1:
                        st.markdown(f"**{sugg['symbol']}**")
                        st.caption(f"📍 Entry: ₹{sugg['entry_price']:.2f}")
                        st.caption(f"🎯 Target: ₹{sugg['target']:.2f}" if sugg['target'] else "Target: N/A")
                        st.caption(f"🛑 Stop: ₹{sugg['stop_loss']:.2f}" if sugg['stop_loss'] else "Stop: N/A")

                    with col2:
                        st.text("")
                        st.text("")
                        if sugg['target'] and sugg['entry_price']:
                            reward = ((sugg['target'] - sugg['entry_price']) / sugg['entry_price']) * 100
                            st.metric("Reward", f"{reward:.1f}%")

                    with col3:
                        st.text("")
                        st.text("")
                        if sugg['stop_loss'] and sugg['entry_price']:
                            risk = ((sugg['entry_price'] - sugg['stop_loss']) / sugg['entry_price']) * 100
                            st.metric("Risk", f"{risk:.1f}%")

                    with col4:
                        st.text("")
                        st.text("")
                        if st.button("✅ Approve", key=f"approve_{sugg['id']}"):
                            try:
                                # Send email alert
                                send_alert_email(sugg)
                                # Update status
                                update_suggestion_status(sugg['id'], 'approved', 'Approved & alerted')
                                log_event(f"Signal approved: {sugg['symbol']}", "INFO", f"{sugg['action']} @ ₹{sugg['entry_price']:.2f}")
                                st.success("✅ Alert sent & signal approved!")
                                st.rerun()
                            except Exception as e:
                                st.error(f"❌ Failed: {str(e)}")
                                logger.error(f"Error approving signal: {str(e)}")

                    st.markdown(f"**Analysis:** {sugg['trend_analysis'][:150]}...")
                    st.markdown(f"*Rule: {sugg['rule_triggered']}*")
                    st.markdown("---")

        # SELL Signals
        if sell_signals:
            st.markdown("#### 🔴 SELL Signals")
            for sugg in sell_signals:
                with st.container():
                    col1, col2, col3, col4 = st.columns([2, 1, 1, 1])

                    with col1:
                        st.markdown(f"**{sugg['symbol']}**")
                        st.caption(f"📍 Entry: ₹{sugg['entry_price']:.2f}")
                        st.caption(f"🎯 Target: ₹{sugg['target']:.2f}" if sugg['target'] else "Target: N/A")
                        st.caption(f"🛑 Stop: ₹{sugg['stop_loss']:.2f}" if sugg['stop_loss'] else "Stop: N/A")

                    with col2:
                        st.text("")
                        st.text("")
                        if sugg['target'] and sugg['entry_price']:
                            reward = ((sugg['entry_price'] - sugg['target']) / sugg['entry_price']) * 100
                            st.metric("Reward", f"{reward:.1f}%")

                    with col3:
                        st.text("")
                        st.text("")
                        if sugg['stop_loss'] and sugg['entry_price']:
                            risk = ((sugg['stop_loss'] - sugg['entry_price']) / sugg['entry_price']) * 100
                            st.metric("Risk", f"{risk:.1f}%")

                    with col4:
                        st.text("")
                        st.text("")
                        if st.button("✅ Approve", key=f"approve_{sugg['id']}"):
                            try:
                                # Send email alert
                                send_alert_email(sugg)
                                # Update status
                                update_suggestion_status(sugg['id'], 'approved', 'Approved & alerted')
                                log_event(f"Signal approved: {sugg['symbol']}", "INFO", f"{sugg['action']} @ ₹{sugg['entry_price']:.2f}")
                                st.success("✅ Alert sent & signal approved!")
                                st.rerun()
                            except Exception as e:
                                st.error(f"❌ Failed: {str(e)}")
                                logger.error(f"Error approving signal: {str(e)}")

                    st.markdown(f"**Analysis:** {sugg['trend_analysis'][:150]}...")
                    st.markdown(f"*Rule: {sugg['rule_triggered']}*")
                    st.markdown("---")

# ============================================================================
# TAB 3: ACTIVE SIGNALS
# ============================================================================

elif app_mode == "📊 Active Signals":
    st.markdown("# 📊 Active Trading Signals")

    suggestions = get_active_suggestions()

    if not suggestions:
        st.info("💡 No active signals.")
    else:
        # Convert to DataFrame for easier display
        df_signals = pd.DataFrame([
            {
                'Symbol': s['symbol'],
                'Action': s['action'],
                'Entry (₹)': f"{s['entry_price']:.2f}",
                'Target (₹)': f"{s['target']:.2f}" if s['target'] else "N/A",
                'Stop (₹)': f"{s['stop_loss']:.2f}" if s['stop_loss'] else "N/A",
                'Status': s['status'],
                'Rule': s['rule_triggered'][:30] + "..." if len(s['rule_triggered']) > 30 else s['rule_triggered']
            }
            for s in suggestions
        ])

        st.dataframe(df_signals, use_container_width=True, hide_index=True)

        # Statistics
        st.markdown("### 📈 Signal Statistics")
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            buy_count = len([s for s in suggestions if s['action'] == 'BUY'])
            st.metric("🟢 BUY Signals", buy_count)

        with col2:
            sell_count = len([s for s in suggestions if s['action'] == 'SELL'])
            st.metric("🔴 SELL Signals", sell_count)

        with col3:
            hold_count = len([s for s in suggestions if s['action'] == 'HOLD'])
            st.metric("⚪ HOLD Signals", hold_count)

        with col4:
            total = len(suggestions)
            st.metric("📌 Total", total)

# ============================================================================
# TAB 4: HISTORY
# ============================================================================

elif app_mode == "📋 History":
    st.markdown("# 📋 Signal History & Performance")

    # Get closed suggestions
    history = get_suggestion_history(limit=50)

    if not history:
        st.info("💡 No closed signals yet.")
    else:
        st.markdown(f"### Recent Closed Signals ({len(history)})")

        # Convert to DataFrame
        df_history = pd.DataFrame([
            {
                'Symbol': s['symbol'],
                'Action': s['action'],
                'Entry (₹)': f"{s['entry_price']:.2f}",
                'Target (₹)': f"{s['target']:.2f}" if s['target'] else "N/A",
                'Status': s['status'],
                'Date': s['created_at'][:10] if 'created_at' in s else "N/A"
            }
            for s in history
        ])

        st.dataframe(df_history, use_container_width=True, hide_index=True)

        # Win rate calculation
        st.markdown("### 📊 Performance Metrics")
        closed = [s for s in history if s['status'] == 'closed']

        if closed:
            win_count = len([s for s in closed if s['action'] == 'BUY' and s['target'] is not None])
            total_closed = len(closed)
            win_rate = (win_count / total_closed * 100) if total_closed > 0 else 0

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Closed Signals", total_closed)
            with col2:
                st.metric("Win Rate", f"{win_rate:.1f}%")
            with col3:
                st.metric("Total Signals", len(history))

# ============================================================================
# TAB 5: SETTINGS
# ============================================================================

elif app_mode == "⚙️ Settings":
    st.markdown("# ⚙️ Settings & Configuration")

    # Tabs for settings
    settings_tab1, settings_tab2, settings_tab3 = st.tabs(["📧 Email", "📊 Win-Rate", "📝 Logs"])

    with settings_tab1:
        st.markdown("### 📧 Email Notifications")
        col1, col2 = st.columns([3, 1])

        with col1:
            email = st.text_input(
                "Email Address for Alerts",
                value="your-email@gmail.com",
                help="Where to send alert notifications"
            )

        with col2:
            if st.button("✅ Test Email"):
                st.info("📧 Test email would be sent (implement in email_notifier.py)")

        st.markdown("---")

        st.markdown("### ⏰ Scheduler Configuration")
        st.info("📅 Daily analysis runs at **3:45 PM** (15:45) IST")
        st.info("📊 Uses **14-day** historical data from yfinance")
        st.info("🔄 Next run: Check logs in Logs tab")

    with settings_tab2:
        st.markdown("### 📊 Signal Performance & Win-Rate Tracking")

        # Get historical data
        history = get_suggestion_history(limit=100)

        if history:
            closed_signals = [s for s in history if s['status'] == 'closed']

            if closed_signals:
                # Calculate win/loss metrics
                wins = len([s for s in closed_signals if s['pnl_amount'] and s['pnl_amount'] > 0])
                losses = len([s for s in closed_signals if s['pnl_amount'] and s['pnl_amount'] < 0])
                breakeven = len([s for s in closed_signals if s['pnl_amount'] and abs(s['pnl_amount']) < 1])

                total_closed = len(closed_signals)
                win_rate = (wins / total_closed * 100) if total_closed > 0 else 0

                # Display metrics
                col1, col2, col3, col4 = st.columns(4)

                with col1:
                    st.metric("Win Rate", f"{win_rate:.1f}%", delta=f"{wins - losses}" if (wins - losses) != 0 else 0)

                with col2:
                    st.metric("✅ Wins", wins)

                with col3:
                    st.metric("❌ Losses", losses)

                with col4:
                    st.metric("⚖️ Breakeven", breakeven)

                st.markdown("---")

                # Performance threshold warning
                if win_rate < 45:
                    st.error(f"⚠️ Win rate below 45%. Consider adjusting trading rules.")
                elif win_rate < 50:
                    st.warning(f"⚠️ Win rate below 50%. Monitor and adjust if needed.")
                elif win_rate >= 55:
                    st.success(f"✅ Win rate above 55%. Rules are performing well!")

                st.markdown("---")

                # Volatility Filter Status
                st.markdown("### 📈 Volatility Filter Status")
                st.info(
                    "🔴 Volatility filter is **ACTIVE**: Signals are skipped when ATR > 150% of 20-day average"
                )
                st.info(
                    "✅ RSI Confirmation filter is **ACTIVE**: RSI must show reversal (bounce) from extreme"
                )
                st.info(
                    "✅ Price Strength filter is **ACTIVE**: Price must move in signal direction"
                )

                st.markdown("---")

                # Recent signals by rule
                st.markdown("### 📋 Recent Signals by Rule")

                rule_stats = {}
                for sig in closed_signals[-20:]:
                    rule = sig['rule_triggered']
                    if rule not in rule_stats:
                        rule_stats[rule] = {'total': 0, 'wins': 0}
                    rule_stats[rule]['total'] += 1
                    if sig['pnl_amount'] and sig['pnl_amount'] > 0:
                        rule_stats[rule]['wins'] += 1

                if rule_stats:
                    rule_df = pd.DataFrame([
                        {
                            'Rule': rule,
                            'Total': stats['total'],
                            'Wins': stats['wins'],
                            'Win Rate': f"{stats['wins'] / stats['total'] * 100:.1f}%"
                        }
                        for rule, stats in rule_stats.items()
                    ])

                    st.dataframe(rule_df, use_container_width=True, hide_index=True)

            else:
                st.info("💡 No closed signals yet. Complete trades to see performance metrics.")

        else:
            st.info("💡 No signal history yet.")

    with settings_tab3:
        st.markdown("### 📝 Recent System Logs")

        logs = get_logs(limit=15)

        if logs:
            df_logs = pd.DataFrame([
                {
                    'Time': log['timestamp'],
                    'Level': log['level'],
                    'Event': log['event'],
                    'Details': log['details'][:50] + "..." if log['details'] and len(log['details']) > 50 else log['details']
                }
                for log in logs
            ])

            st.dataframe(df_logs, use_container_width=True, hide_index=True)
        else:
            st.info("No logs yet.")

        st.markdown("---")

        st.markdown("### 🗑️ Database Maintenance")
        if st.button("🗑️ Clear Old Signals (older than 30 days)"):
            deleted = clear_old_suggestions(days=30)
            st.success(f"✅ Deleted {deleted} old signals")
            log_event("Cleaned old signals", "INFO", f"Deleted {deleted} signals")

# ============================================================================
# FOOTER
# ============================================================================

st.markdown("---")
st.markdown("""
<div style="text-align: center; padding: 20px; color: #666;">
    <p><strong>Labh Trading Assistant</strong> | Phase 5: Streamlit Dashboard</p>
    <p>📊 EOD Trading Signals | 🤖 Rule-Based Analysis | 💡 Manual Approval Gate</p>
    <p style="font-size: 12px;">Last updated: 2026-05-02</p>
</div>
""", unsafe_allow_html=True)
