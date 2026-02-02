#!/usr/bin/env python3
"""
One-time script to obtain a Google OAuth refresh token (Gmail + Drive).

Uses the same GMAIL_CLIENT_ID / GMAIL_CLIENT_SECRET; the token will work for
both Gmail and Google Drive. Enable the Gmail API and Drive API in your
Google Cloud project.

Prerequisites:
  1. Create OAuth 2.0 credentials in Google Cloud Console (Web application).
  2. Add the exact redirect URI (printed when you run this script) in the OAuth client.
  3. Add GMAIL_CLIENT_ID and GMAIL_CLIENT_SECRET to backend/.env

Run from backend directory:
  python get_gmail_token.py

Then add the printed GMAIL_REFRESH_TOKEN to your .env file.
"""

import json
import os
import tempfile

from dotenv import load_dotenv
from google_auth_oauthlib.flow import InstalledAppFlow

from google_scopes import GOOGLE_OAUTH_SCOPES

load_dotenv()

SCOPES = GOOGLE_OAUTH_SCOPES
# Fixed port so redirect_uri matches what you add in Google Cloud Console
REDIRECT_PORT = 8765


def main():
    client_id = os.getenv("GMAIL_CLIENT_ID", "").strip()
    client_secret = os.getenv("GMAIL_CLIENT_SECRET", "").strip()

    if not client_id or not client_secret:
        print("Error: GMAIL_CLIENT_ID and GMAIL_CLIENT_SECRET must be set in .env")
        print("Add them to backend/.env and run this script again.")
        return 1

    # Exact URI the library will send to Google (must match Google Console exactly)
    exact_redirect_uri = f"http://localhost:{REDIRECT_PORT}/"
    print("\n" + "=" * 60)
    print("BEFORE continuing, add this redirect URI in Google Cloud Console:")
    print("=" * 60)
    print("  1. Go to: https://console.cloud.google.com/apis/credentials")
    print("  2. Open your OAuth 2.0 Client ID (the one used by this app)")
    print("  3. Under 'Authorized redirect URIs' click ADD URI")
    print("  4. Paste this EXACT value (copy the line below):")
    print()
    print(f"      {exact_redirect_uri}")
    print()
    print("  5. Client type must be 'Web application' (not Desktop app)")
    print("  6. Click SAVE and wait ~1 minute")
    print("=" * 60 + "\n")
    input("Press Enter after you have added the redirect URI and saved... ")

    # Redirect URI must match exactly what is configured in Google Cloud Console
    credentials_config = {
        "installed": {
            "client_id": client_id,
            "client_secret": client_secret,
            "redirect_uris": [exact_redirect_uri],
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
        }
    }

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".json", delete=False
    ) as f:
        json.dump(credentials_config, f, indent=2)
        temp_path = f.name

    try:
        print(f"Opening browser for Google sign-in (Gmail + Drive) (redirect: {exact_redirect_uri})...")
        flow = InstalledAppFlow.from_client_secrets_file(temp_path, SCOPES)
        # prompt='consent' forces the consent screen so Google returns a refresh_token
        creds = flow.run_local_server(port=REDIRECT_PORT, prompt="consent")
        refresh_token = creds.refresh_token
        if not refresh_token:
            print("Error: No refresh token in response.")
            return 1
        print("\n" + "=" * 50)
        print("Add this line to your backend/.env file:")
        print("=" * 50)
        print(f'GMAIL_REFRESH_TOKEN="{refresh_token}"')
        print("=" * 50 + "\n")
        return 0
    finally:
        os.unlink(temp_path)


if __name__ == "__main__":
    exit(main())
