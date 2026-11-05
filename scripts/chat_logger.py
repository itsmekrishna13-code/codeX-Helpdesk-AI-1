"""chat_logger.py — log chat interactions to Supabase for analytics and debugging.

Credentials come from the environment only. Logging is best-effort: every
function returns a safe value and never raises.
"""

import os
import re

import httpx
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.environ.get("SUPABASE_URL", "").rstrip("/")
SUPABASE_SERVICE_KEY = os.environ.get("SUPABASE_SERVICE_KEY", "")

# Never store personal data in the log tables. Redaction runs before the insert
# so a student who pastes an email, phone number or ID number is protected.
_PII_PATTERNS = (
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "[email]"),
    (re.compile(r"(?:\+91[\s-]?)?\b[6-9]\d{9}\b"), "[phone]"),
    (re.compile(r"\b\d{12}\b"), "[id-number]"),
)


def redact_pii(text: str) -> str:
    """Mask emails, Indian mobile numbers and 12-digit IDs in logged text."""
    cleaned = text or ""
    for pattern, replacement in _PII_PATTERNS:
        cleaned = pattern.sub(replacement, cleaned)
    return cleaned


def _headers() -> dict:
    return {
        "apikey": SUPABASE_SERVICE_KEY,
        "Authorization": "Bearer " + SUPABASE_SERVICE_KEY,
        "Content-Type": "application/json",
    }


def log_chat(
    session_id: str,
    question: str,
    answer: str,
    latency_ms: int,
    language: str = "en",
    confidence: float = None,
) -> str | None:
    """Insert one row into chat_logs.

    Returns the inserted row id as a string on success, ``None`` on any
    failure. The id is what the feedback endpoint expects, so the client can
    attach a thumbs up/down to the exact answer it saw.
    """
    if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
        return None
    try:
        payload = {
            "session_id": session_id,
            "question": redact_pii(question),
            "answer": redact_pii(answer),
            "latency_ms": latency_ms,
            "language": language,
        }
        if confidence is not None:
            payload["confidence"] = confidence
        response = httpx.post(
            SUPABASE_URL + "/rest/v1/chat_logs",
            headers={**_headers(), "Prefer": "return=representation"},
            json=payload,
            timeout=10,
        )
        if response.status_code not in (200, 201):
            return None
        rows = response.json()
        if isinstance(rows, list) and rows:
            row_id = rows[0].get("id")
            return str(row_id) if row_id is not None else None
        return None
    except Exception:
        return None


def get_recent_logs(limit: int = 20) -> list[dict]:
    """Fetch recent chat logs, newest first. Returns [] on failure."""
    if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
        return []
    try:
        response = httpx.get(
            SUPABASE_URL + "/rest/v1/chat_logs",
            headers=_headers(),
            params={"select": "*", "order": "created_at.desc", "limit": str(limit)},
            timeout=10,
        )
        if response.status_code == 200:
            data = response.json()
            return data if data else []
    except Exception:
        pass
    return []


def get_logs_by_session(session_id: str) -> list[dict]:
    """Fetch all chat logs for one session. Returns [] on failure."""
    if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
        return []
    try:
        response = httpx.get(
            SUPABASE_URL + "/rest/v1/chat_logs",
            headers=_headers(),
            params={
                "select": "*",
                "session_id": "eq." + session_id,
                "order": "created_at.desc",
            },
            timeout=10,
        )
        if response.status_code == 200:
            data = response.json()
            return data if data else []
    except Exception:
        pass
    return []
