from pathlib import Path
import os

# ADK/Gemini auth: set before ADK/genai create Client (see ADK deploy/cloud-run docs).
# API key (AI Studio): use GOOGLE_API_KEY and GOOGLE_GENAI_USE_VERTEXAI=false.
# Vertex AI: use GOOGLE_GENAI_USE_VERTEXAI=true + GOOGLE_CLOUD_PROJECT + GOOGLE_CLOUD_LOCATION.
_api_key = os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY")
if _api_key:
    os.environ["GOOGLE_API_KEY"] = _api_key.strip()
    os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "false"
elif os.environ.get("GOOGLE_GENAI_USE_VERTEXAI", "").strip().upper() in ("TRUE", "1"):
    os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "true"

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from dotenv import load_dotenv
from typing import List, Optional
import json
import traceback
import asyncio

from . import database
from .models import Message, Session, Integration, GmailCredentials
from .adk_agent.agent import root_agent

from google.adk.runners import Runner, RunConfig
from google.genai import types

load_dotenv()

app = FastAPI(
    title="Personal Chat Assistant",
    version="1.0.0",
)

# CORS middleware - must be added first
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Handle all unhandled exceptions and return proper CORS response"""
    traceback.print_exc()
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc)},
    )

@app.get("/api/health")
def health_check():
    return {"status": "ok"}

# ADK Runner uses SQLite-backed session service (sessions + history)
adk_runner = Runner(
    app_name="personal_chat_assistant",
    agent=root_agent,
    session_service=database.session_service,
)

# Sessions (SQLite via ADK DatabaseSessionService)
@app.post("/api/sessions", response_model=Session)
async def create_session():
    return await database.create_session_async()

@app.get("/api/sessions", response_model=List[Session])
async def get_sessions():
    return await database.get_all_sessions_async()

@app.get("/api/sessions/{session_id}", response_model=Session)
async def get_session(session_id: str):
    session = await database.get_session_async(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@app.delete("/api/sessions/{session_id}")
async def delete_session(session_id: str):
    deleted = await database.delete_session_async(session_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"status": "ok"}


@app.post("/api/sessions/{session_id}/messages", response_model=Session)
async def post_message(session_id: str, message: Message):
    # Do not add messages here: the ADK Runner uses FileSessionService.append_event
    # to persist both the user message and the assistant response. Adding here would duplicate.
    try:
        user_content = types.Content(parts=[types.Part(text=message.content)])

        async for event in adk_runner.run_async(
            user_id="default",
            session_id=session_id,
            new_message=user_content,
            run_config=RunConfig(),
        ):
            # Consume stream; messages are persisted by session_service.append_event
            pass

        # If the agent produced no reply, append a fallback message to the session.
        session_after = await database.get_session_async(session_id)
        if session_after and session_after.messages and session_after.messages[-1].role == "user":
            await database.append_fallback_message_async(
                session_id,
                Message(role="assistant", content="I couldn't produce a response. Please try again."),
            )

    except Exception as e:
        traceback.print_exc()
        ai_message = Message(role="assistant", content=f"Agent error: {e}.")
        await database.append_fallback_message_async(session_id, ai_message)

    updated_session = await database.get_session_async(session_id)
    if not updated_session:
        raise HTTPException(status_code=404, detail="Session not found")
    return updated_session

# Integrations
@app.get("/api/integrations", response_model=List[Integration])
def get_integrations():
    return [
        Integration(name="gmail", configured=database.is_gmail_configured()),
        Integration(name="google_drive", configured=database.is_gmail_configured()),
    ]

@app.post("/api/integrations/gmail")
def configure_gmail(credentials: GmailCredentials):
    database.save_gmail_credentials(credentials)
    return {"status": "ok"}

# Serve frontend static files when built (e.g. in Docker / Cloud Run)
_STATIC_DIR = Path(__file__).resolve().parent.parent / "frontend" / "dist"
if _STATIC_DIR.exists():
    _STATIC_DIR_RESOLVED = _STATIC_DIR.resolve()

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str):
        if full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="Not found")
        file_path = (_STATIC_DIR / full_path).resolve()
        if not str(file_path).startswith(str(_STATIC_DIR_RESOLVED)):
            raise HTTPException(status_code=404, detail="Not found")
        if file_path.is_file():
            return FileResponse(file_path)
        index_path = _STATIC_DIR / "index.html"
        if index_path.exists():
            return FileResponse(index_path)
        raise HTTPException(status_code=404, detail="Not found")