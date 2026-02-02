"""
Shared OAuth scopes for Google APIs (Gmail + Drive).
Use the same list when obtaining the refresh token and when building API clients,
so one refresh token works for both Gmail and Drive.
"""
GOOGLE_OAUTH_SCOPES = [
    "https://mail.google.com/",
    "https://www.googleapis.com/auth/drive.readonly",
]
