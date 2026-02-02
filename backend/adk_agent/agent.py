"""
Google ADK agent for the personal chat assistant.
Uses Gemini and tools (e.g. Gmail) for agentic behavior.
"""

import os
from typing import List


from ..google_scopes import GOOGLE_OAUTH_SCOPES
from google.adk.agents import Agent
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

from .. import database


def get_latest_emails(max_results: int = 15) -> dict:
    """
    Fetches the user's latest emails from Gmail inbox.
    Use this when the user asks about their email, inbox, or latest mail.

    Args:
        max_results: Maximum number of emails to fetch (default 15).

    Returns:
        dict: status and either "emails_text" (formatted summary) or "error".
    """
    gmail_creds = database.get_gmail_credentials()
    if not gmail_creds:
        return {
            "status": "error",
            "error": "Gmail is not configured. Ask the user to add Gmail credentials in Integrations.",
        }
    try:
        creds = Credentials(
            token=None,
            refresh_token=gmail_creds.refresh_token,
            token_uri="https://oauth2.googleapis.com/token",
            client_id=gmail_creds.client_id,
            client_secret=gmail_creds.client_secret,
            scopes=GOOGLE_OAUTH_SCOPES,
        )
        creds.refresh(Request())
        service = build("gmail", "v1", credentials=creds)
        results = (
            service.users()
            .messages()
            .list(userId="me", maxResults=max_results, labelIds=["INBOX"])
            .execute()
        )
        messages = results.get("messages", [])
        if not messages:
            return {"status": "success", "emails_text": "No recent emails in the inbox."}
        lines = []
        for i, msg_ref in enumerate(messages[:max_results], 1):
            msg = (
                service.users()
                .messages()
                .get(
                    userId="me",
                    id=msg_ref["id"],
                    format="metadata",
                    metadataHeaders=["Subject", "From", "Date"],
                )
                .execute()
            )
            headers = {
                h["name"].lower(): h["value"]
                for h in msg.get("payload", {}).get("headers", [])
            }
            lines.append(
                f"--- Email {i} ---\n"
                f"From: {headers.get('from', '(Unknown)')}\n"
                f"Date: {headers.get('date', '')}\n"
                f"Subject: {headers.get('subject', '(No subject)')}\n"
                f"Preview: {msg.get('snippet', '')}\n"
            )
        return {"status": "success", "emails_text": "\n".join(lines)}
    except Exception as e:
        return {"status": "error", "error": str(e)}


def search_emails(query: str, max_results: int = 25) -> dict:
    """
    Searches the user's Gmail across all mail using a Gmail-style search query.
    Use this when the user asks for mail from a specific sender (e.g. "mail from fenmo"),
    by subject, or any search (e.g. "emails about invoice", "messages from john").
    Supports the same query format as the Gmail search box: from:sender, to:addr,
    subject:..., after:YYYY/MM/DD, is:unread, etc.

    Args:
        query: Gmail search query (e.g. "from:fenmo", "from:fenmo@gmail.com", "subject:invoice").
        max_results: Maximum number of matching emails to return (default 25).

    Returns:
        dict: status and either "emails_text" (formatted summary) or "error".
    """
    gmail_creds = database.get_gmail_credentials()
    if not gmail_creds:
        return {
            "status": "error",
            "error": "Gmail is not configured. Ask the user to add Gmail credentials in Integrations.",
        }
    try:
        creds = Credentials(
            token=None,
            refresh_token=gmail_creds.refresh_token,
            token_uri="https://oauth2.googleapis.com/token",
            client_id=gmail_creds.client_id,
            client_secret=gmail_creds.client_secret,
            scopes=GOOGLE_OAUTH_SCOPES,
        )
        creds.refresh(Request())
        service = build("gmail", "v1", credentials=creds)
        results = (
            service.users()
            .messages()
            .list(userId="me", q=query, maxResults=max_results)
            .execute()
        )
        messages = results.get("messages", [])
        if not messages:
            return {"status": "success", "emails_text": f"No emails found matching: {query}"}
        lines = []
        for i, msg_ref in enumerate(messages[:max_results], 1):
            msg = (
                service.users()
                .messages()
                .get(
                    userId="me",
                    id=msg_ref["id"],
                    format="metadata",
                    metadataHeaders=["Subject", "From", "Date"],
                )
                .execute()
            )
            headers = {
                h["name"].lower(): h["value"]
                for h in msg.get("payload", {}).get("headers", [])
            }
            lines.append(
                f"--- Email {i} ---\n"
                f"From: {headers.get('from', '(Unknown)')}\n"
                f"Date: {headers.get('date', '')}\n"
                f"Subject: {headers.get('subject', '(No subject)')}\n"
                f"Preview: {msg.get('snippet', '')}\n"
            )
        return {"status": "success", "emails_text": "\n".join(lines)}
    except Exception as e:
        return {"status": "error", "error": str(e)}


def get_recent_drive_files(max_results: int = 20) -> dict:
    """
    Fetches the user's recently modified files from Google Drive, including open links.
    Use this when the user asks about their Google Drive, recent files, documents, folders,
    or when they ask for a link to a specific file (e.g. "link for my resume" or "aviroop resume 2026").
    When the user asks for a link to a file, match the file by name and provide its Link.

    Args:
        max_results: Maximum number of files to fetch (default 20).

    Returns:
        dict: status and either "files_text" (formatted list with Name, Type, Modified, Link) or "error".
    """
    gmail_creds = database.get_gmail_credentials()
    if not gmail_creds:
        return {
            "status": "error",
            "error": "Google Drive is not configured. Ask the user to add Google credentials in Integrations (same as Gmail).",
        }
    try:
        creds = Credentials(
            token=None,
            refresh_token=gmail_creds.refresh_token,
            token_uri="https://oauth2.googleapis.com/token",
            client_id=gmail_creds.client_id,
            client_secret=gmail_creds.client_secret,
            scopes=GOOGLE_OAUTH_SCOPES,
        )
        creds.refresh(Request())
        service = build("drive", "v3", credentials=creds)
        results = (
            service.files()
            .list(
                pageSize=max_results,
                fields="files(id,name,mimeType,modifiedTime,webViewLink)",
                orderBy="modifiedTime desc",
            )
            .execute()
        )
        files = results.get("files", [])
        files = [f for f in files if f.get("name")]
        if not files:
            return {"status": "success", "files_text": "No recent files in Google Drive."}
        lines = []
        for i, f in enumerate(files, 1):
            name = f.get("name", "(unnamed)")
            mime = f.get("mimeType", "")
            modified = (f.get("modifiedTime") or "")[:10]
            link = f.get("webViewLink", "")
            line = f"--- File {i} ---\nName: {name}\nType: {mime}\nModified: {modified}\n"
            if link:
                line += f"Link: {link}\n"
            lines.append(line)
        return {"status": "success", "files_text": "\n".join(lines)}
    except Exception as e:
        return {"status": "error", "error": str(e)}


root_agent = Agent(
    name="personal_assistant",
    model="gemini-2.5-flash",
    description="Personal assistant that can chat, check the user's Gmail, and list their recent Google Drive files when asked.",
    instruction=(
        "You are a helpful personal assistant with access to the user's Gmail and Google Drive. "
        "For email: (1) When the user asks for mail from a specific sender (e.g. 'mail from fenmo', 'emails from john'), or to search for something in their mail (e.g. 'emails about invoice', 'messages from support'), use search_emails with a Gmail-style query. For a sender name or email, use from:<name_or_email> (e.g. from:fenmo, from:fenmo@gmail.com). search_emails searches ALL mail, not just the latest few. (2) When the user just asks about their inbox, latest emails, or what came today, use get_latest_emails. Always call the appropriate tool first, then summarize. If a tool returns status 'error', tell the user exactly what it says (e.g. that Gmail is not configured and they should add credentials in Integrations). "
        "For Drive: When the user asks about Google Drive, recent files, documents, folders, or a link to a file (e.g. 'link for my resume'), call get_recent_drive_files. The tool returns Name and Link for each file; if they ask for a link, find the matching file by name and give them the Link. If the tool returns an error, tell the user. "
        "Otherwise respond helpfully in conversation. Keep responses clear and concise."
    ),
    tools=[get_latest_emails, search_emails, get_recent_drive_files],
)
