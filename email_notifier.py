"""
Phase 6: Email Notifier
Send email alerts when trading signals are approved.
"""

import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from dotenv import load_dotenv
import os

logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# ============================================================================
# CONFIGURATION
# ============================================================================

# Email settings (from .env file)
EMAIL_SENDER = os.getenv('EMAIL_SENDER', 'your-email@gmail.com')
EMAIL_PASSWORD = os.getenv('EMAIL_APP_PASSWORD', 'your-16-char-app-password')
EMAIL_RECIPIENT = os.getenv('EMAIL_RECIPIENT', EMAIL_SENDER)
SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
SMTP_PORT = int(os.getenv('SMTP_PORT', '587'))

# ============================================================================
# EMAIL ALERT FUNCTION
# ============================================================================

def send_alert_email(suggestion: dict) -> bool:
    """
    Send email alert for approved trading signal.

    Args:
        suggestion: Dictionary with signal details (from database)
            {
                'id': int,
                'symbol': str,
                'action': str ('BUY' or 'SELL'),
                'entry_price': float,
                'target': float,
                'stop_loss': float,
                'trend_analysis': str,
                'rule_triggered': str
            }

    Returns:
        Boolean indicating success
    """
    try:
        # Prepare email content
        symbol = suggestion.get('symbol', 'N/A')
        action = suggestion.get('action', 'HOLD')
        entry = suggestion.get('entry_price', 0)
        target = suggestion.get('target')
        stop_loss = suggestion.get('stop_loss')
        analysis = suggestion.get('trend_analysis', 'N/A')
        rule = suggestion.get('rule_triggered', 'N/A')

        # Calculate reward/risk
        reward_pct = None
        risk_pct = None

        if action == 'BUY' and target and entry:
            reward_pct = ((target - entry) / entry) * 100

        if action == 'SELL' and target and entry:
            reward_pct = ((entry - target) / entry) * 100

        if stop_loss and entry:
            if action == 'BUY':
                risk_pct = ((entry - stop_loss) / entry) * 100
            else:  # SELL
                risk_pct = ((stop_loss - entry) / entry) * 100

        # Email subject
        action_emoji = "🟢 BUY" if action == "BUY" else "🔴 SELL" if action == "SELL" else "⚪ HOLD"
        subject = f"🎯 NEW SIGNAL: {symbol} | {action_emoji}"

        # Email body (HTML)
        html_body = f"""
        <html>
            <head>
                <style>
                    body {{
                        font-family: Arial, sans-serif;
                        background-color: #f5f5f5;
                    }}
                    .container {{
                        max-width: 600px;
                        margin: 0 auto;
                        background-color: white;
                        padding: 20px;
                        border-radius: 8px;
                        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                    }}
                    .header {{
                        text-align: center;
                        border-bottom: 2px solid #333;
                        padding-bottom: 15px;
                        margin-bottom: 15px;
                    }}
                    .symbol {{
                        font-size: 32px;
                        font-weight: bold;
                        color: #333;
                    }}
                    .action {{
                        font-size: 24px;
                        margin-top: 10px;
                        color: {"#28a745" if action == "BUY" else "#dc3545" if action == "SELL" else "#6c757d"};
                    }}
                    .section {{
                        margin: 20px 0;
                        padding: 15px;
                        background-color: #f9f9f9;
                        border-left: 4px solid {"#28a745" if action == "BUY" else "#dc3545" if action == "SELL" else "#6c757d"};
                    }}
                    .label {{
                        font-weight: bold;
                        color: #666;
                        font-size: 12px;
                        text-transform: uppercase;
                    }}
                    .value {{
                        font-size: 18px;
                        color: #333;
                        margin-top: 5px;
                    }}
                    .metrics {{
                        display: grid;
                        grid-template-columns: 1fr 1fr;
                        gap: 15px;
                        margin-top: 15px;
                    }}
                    .metric {{
                        padding: 10px;
                        background-color: white;
                        border-radius: 4px;
                        text-align: center;
                    }}
                    .metric-label {{
                        font-size: 11px;
                        color: #999;
                        text-transform: uppercase;
                    }}
                    .metric-value {{
                        font-size: 20px;
                        font-weight: bold;
                        color: #333;
                        margin-top: 5px;
                    }}
                    .analysis {{
                        background-color: #e8f4f8;
                        padding: 15px;
                        border-radius: 4px;
                        border-left: 4px solid #0066cc;
                        margin: 15px 0;
                    }}
                    .footer {{
                        text-align: center;
                        color: #999;
                        font-size: 12px;
                        margin-top: 20px;
                        padding-top: 15px;
                        border-top: 1px solid #eee;
                    }}
                    .warning {{
                        background-color: #fff3cd;
                        padding: 10px;
                        border-radius: 4px;
                        border-left: 4px solid #ffc107;
                        margin: 15px 0;
                        font-size: 12px;
                        color: #856404;
                    }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <div class="symbol">{symbol}</div>
                        <div class="action">{action_emoji}</div>
                    </div>

                    <div class="section">
                        <div class="label">📍 Entry Price</div>
                        <div class="value">₹{entry:.2f}</div>
                    </div>

                    <div class="metrics">
                        <div class="metric">
                            <div class="metric-label">🎯 Target</div>
                            <div class="metric-value">₹{target:.2f if target else "N/A"}</div>
                            {f'<div style="font-size: 12px; color: #28a745; margin-top: 5px;">+{reward_pct:.1f}%</div>' if reward_pct and reward_pct > 0 else ''}
                        </div>
                        <div class="metric">
                            <div class="metric-label">🛑 Stop Loss</div>
                            <div class="metric-value">₹{stop_loss:.2f if stop_loss else "N/A"}</div>
                            {f'<div style="font-size: 12px; color: #dc3545; margin-top: 5px;">-{risk_pct:.1f}%</div>' if risk_pct and risk_pct > 0 else ''}
                        </div>
                    </div>

                    <div class="analysis">
                        <strong>📊 Trend Analysis</strong><br>
                        {analysis}
                    </div>

                    <div class="section">
                        <div class="label">✅ Rule Triggered</div>
                        <div class="value" style="font-size: 14px;">{rule}</div>
                    </div>

                    <div class="warning">
                        ⚠️ <strong>Important:</strong> This is an automated signal recommendation. Always review the chart and market conditions before placing a trade. Risk management is your responsibility.
                    </div>

                    <div class="footer">
                        <p>Labh Trading Assistant | Rule-Based Analysis Engine</p>
                        <p>Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} IST</p>
                    </div>
                </div>
            </body>
        </html>
        """

        # Plain text fallback
        text_body = f"""
        TRADING SIGNAL ALERT
        =====================

        Symbol: {symbol}
        Action: {action}

        Entry Price: ₹{entry:.2f}
        Target: ₹{target:.2f if target else "N/A"}
        Stop Loss: ₹{stop_loss:.2f if stop_loss else "N/A"}

        {f'Reward: +{reward_pct:.1f}%' if reward_pct else ''}
        {f'Risk: -{risk_pct:.1f}%' if risk_pct else ''}

        Analysis:
        {analysis}

        Rule Triggered:
        {rule}

        ⚠️  DISCLAIMER:
        This is an automated signal recommendation. Always review the chart and
        market conditions before placing a trade. Risk management is your responsibility.

        Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} IST
        Labh Trading Assistant
        """

        # Send email
        return _send_email(EMAIL_SENDER, EMAIL_RECIPIENT, subject, text_body, html_body)

    except Exception as e:
        logger.error(f"Error creating email alert: {str(e)}")
        return False


def _send_email(sender: str, recipient: str, subject: str, text_body: str, html_body: str) -> bool:
    """
    Send email via SMTP server.

    Args:
        sender: Sender email address
        recipient: Recipient email address
        subject: Email subject
        text_body: Plain text email body
        html_body: HTML email body

    Returns:
        Boolean indicating success
    """
    try:
        # Validate configuration
        if not sender or not recipient or sender == 'your-email@gmail.com':
            logger.warning("Email not configured. Set EMAIL_SENDER and EMAIL_RECIPIENT in .env")
            logger.info(f"Would send email to: {recipient}")
            return False

        # Create message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = sender
        msg['To'] = recipient

        # Attach text and HTML parts
        part1 = MIMEText(text_body, 'plain')
        part2 = MIMEText(html_body, 'html')
        msg.attach(part1)
        msg.attach(part2)

        # Send email
        logger.info(f"Sending email to {recipient}...")

        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()  # Enable TLS encryption
            server.login(sender, EMAIL_PASSWORD)
            server.send_message(msg)

        logger.info(f"✓ Email sent successfully to {recipient}")
        return True

    except smtplib.SMTPAuthenticationError:
        logger.error("❌ Email authentication failed. Check EMAIL_SENDER and EMAIL_APP_PASSWORD in .env")
        return False
    except smtplib.SMTPException as e:
        logger.error(f"❌ SMTP error: {str(e)}")
        return False
    except Exception as e:
        logger.error(f"❌ Error sending email: {str(e)}")
        return False


def send_test_email(recipient: str = None) -> bool:
    """
    Send a test email to verify configuration.

    Args:
        recipient: Recipient email address (uses EMAIL_RECIPIENT if not provided)

    Returns:
        Boolean indicating success
    """
    recipient = recipient or EMAIL_RECIPIENT

    subject = "🧪 Labh Trading Assistant - Test Email"

    html_body = """
    <html>
        <head>
            <style>
                body { font-family: Arial, sans-serif; }
                .container { max-width: 600px; margin: 0 auto; padding: 20px; }
                .success { color: #28a745; font-size: 24px; text-align: center; }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="success">✅ Email Configuration Works!</div>
                <p>This is a test email from Labh Trading Assistant.</p>
                <p>Your email alerts are configured and ready to receive trading signals.</p>
                <p style="color: #999; font-size: 12px; margin-top: 20px;">
                    If you received this email, your SMTP configuration is correct.
                </p>
            </div>
        </body>
    </html>
    """

    text_body = """
    ✅ Email Configuration Works!

    This is a test email from Labh Trading Assistant.
    Your email alerts are configured and ready to receive trading signals.

    If you received this email, your SMTP configuration is correct.
    """

    return _send_email(EMAIL_SENDER, recipient, subject, text_body, html_body)


# ============================================================================
# TEST / DEMO
# ============================================================================

if __name__ == "__main__":
    """Test email notifier."""
    print("\n" + "="*80)
    print("PHASE 6: Testing Email Notifier")
    print("="*80 + "\n")

    # Test 1: Send test email
    print("Test 1: Sending test email...")
    success = send_test_email()
    if success:
        print("✓ Test email sent successfully\n")
    else:
        print("✗ Test email failed (check .env configuration)\n")

    # Test 2: Send sample signal alert
    print("Test 2: Sending sample signal alert...")
    sample_signal = {
        'id': 1,
        'symbol': 'INFY.NS',
        'action': 'BUY',
        'entry_price': 2150.00,
        'target': 2258.00,
        'stop_loss': 2086.00,
        'trend_analysis': 'RSI oversold at 28 with price below 21-EMA. Classic bounce setup confirmed by MACD bullish crossover.',
        'rule_triggered': 'Rule 1: Oversold Bounce + Rule 3: MACD Bullish Crossover'
    }

    success = send_alert_email(sample_signal)
    if success:
        print("✓ Sample signal alert sent successfully\n")
    else:
        print("✗ Sample signal alert failed\n")

    print("="*80)
    print("Email Notifier Test Complete!")
    print("="*80 + "\n")
