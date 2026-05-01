"""
Phase 1: Fyers OAuth2 Authentication
Handles OAuth2 flow to obtain and store Fyers access token.
"""

import os
from dotenv import load_dotenv

# TODO: Implement OAuth2 flow
# 1. Generate authorization URL
# 2. Open browser for user login
# 3. Capture auth code from callback
# 4. Exchange auth code for access token
# 5. Save token to .env file

load_dotenv()

FYERS_CLIENT_ID = os.getenv("FYERS_CLIENT_ID")
FYERS_SECRET_KEY = os.getenv("FYERS_SECRET_KEY")
FYERS_REDIRECT_URL = os.getenv("FYERS_REDIRECT_URL", "http://localhost:5000/callback")

if __name__ == "__main__":
    print("OAuth2 Authentication Flow")
    print("=" * 50)
    print("TODO: Implement OAuth2 login")
