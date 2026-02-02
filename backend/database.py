"""
Session storage using ADK DatabaseSessionService (SQLite).
History (events) is managed by the same service.
"""
import json
import os
from pathlib import Path
from typing import List, Optional, Any
from datetime import datetime
import uuid

# ADK imports
from google.adk.sessions import DatabaseSessionService
from google.adk.sessions.base_session_service import GetSessionConfig, ListSessionsResponse
from google.adk.sessions.session import Session as AdkSession
from google.adk.events.event import Event as AdkEvent
from google.genai import types

from .models import Session, Message, GmailCredentials

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
SECRETS_DIR = os.path.join(os.path.dirname(__file__), "secrets")

APP_NAME = "personal_chat_assistant"
USER_ID = "default"
AGENT_NAME = "personal_assistant"


def _ensure_dirs():
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(SECRETS_DIR, exist_ok=True)


_ensure_dirs()

# SQLite DB for ADK sessions and history (single file, no JSON dir)
# Use sync driver (sqlite://) to avoid SQLAlchemy MissingGreenlet with aiosqlite in this stack
_db_path = Path(DATA_DIR).absolute() / "agent_sessions.db"
DB_URL = f"sqlite:///{_db_path.as_posix()}"

# ADK session service: sync SQLite avoids greenlet/await_only errors
session_service = DatabaseSessionService(db_url=DB_URL)


def _adk_events_to_messages(events) -> List[Message]:
    """Map ADK session events to our Message list."""
    messages = []
    if not events:
        return messages
    for ev in events:
        if ev.partial or not ev.content or not ev.content.parts:
            continue
        text = ""
        for part in ev.content.parts:
            if part.text:
                text += part.text
        if not text:
            continue
        role = "user" if ev.author == "user" else "assistant"
        messages.append(Message(role=role, content=text))
    return messages


def _adk_session_to_session(adk: AdkSession, include_events: bool = True) -> Session:
    """Map ADK Session to our Session model."""
    created_at = datetime.fromtimestamp(adk.last_update_time)
    messages = _adk_events_to_messages(adk.events) if include_events and adk.events else []
    return Session(
        id=adk.id,
        created_at=created_at,
        messages=messages,
    )


# --- Async API for REST (uses DatabaseSessionService) ---


async def create_session_async() -> Session:
    """Create a new session in SQLite and return our Session model."""
    adk_session = await session_service.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        state=None,
        session_id=None,
    )
    return _adk_session_to_session(adk_session, include_events=False)


async def get_session_async(session_id: str) -> Optional[Session]:
    """Load session and full history from SQLite."""
    adk_session = await session_service.get_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=session_id,
        config=None,
    )
    if not adk_session:
        return None
    return _adk_session_to_session(adk_session, include_events=True)


async def get_all_sessions_async() -> List[Session]:
    """List all sessions (metadata only, no message bodies for list view)."""
    response = await session_service.list_sessions(
        app_name=APP_NAME,
        user_id=USER_ID,
    )
    sessions = []
    for adk in response.sessions:
        s = _adk_session_to_session(adk, include_events=False)
        sessions.append(s)
    # Sort by created_at desc (we use last_update_time as proxy)
    sessions.sort(key=lambda s: s.created_at, reverse=True)
    return sessions


async def delete_session_async(session_id: str) -> bool:
    """Delete a session and its history from SQLite."""
    try:
        await session_service.delete_session(
            app_name=APP_NAME,
            user_id=USER_ID,
            session_id=session_id,
        )
        return True
    except Exception:
        return False


async def append_fallback_message_async(session_id: str, message: Message) -> None:
    """
    Append a single message (e.g. fallback or error reply) to a session.
    Used when the agent produces no reply or when an exception occurs.
    """
    adk_session = await session_service.get_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=session_id,
        config=None,
    )
    if not adk_session:
        return
    author = "user" if message.role == "user" else AGENT_NAME
    event = AdkEvent(
        id=str(uuid.uuid4()),
        invocation_id="n/a",
        author=author,
        content=types.Content(parts=[types.Part(text=message.content)]),
        timestamp=datetime.now().timestamp(),
    )
    await session_service.append_event(session=adk_session, event=event)


# --- Gmail / secrets (unchanged) ---


def save_gmail_credentials(credentials: GmailCredentials):
    credentials_path = os.path.join(SECRETS_DIR, "gmail_credentials.json")
    with open(credentials_path, "w") as f:
        json.dump(credentials.dict(), f, indent=4)


def get_gmail_credentials() -> Optional[GmailCredentials]:
    credentials_path = os.path.join(SECRETS_DIR, "gmail_credentials.json")
    if os.path.exists(credentials_path):
        with open(credentials_path, "r") as f:
            data = json.load(f)
            return GmailCredentials(**data)
    client_id = os.environ.get("GMAIL_CLIENT_ID", "").strip()
    client_secret = os.environ.get("GMAIL_CLIENT_SECRET", "").strip()
    refresh_token = os.environ.get("GMAIL_REFRESH_TOKEN", "").strip()
    if client_id and client_secret and refresh_token:
        return GmailCredentials(
            client_id=client_id,
            client_secret=client_secret,
            refresh_token=refresh_token,
        )
    return None


def is_gmail_configured() -> bool:
    return get_gmail_credentials() is not None
