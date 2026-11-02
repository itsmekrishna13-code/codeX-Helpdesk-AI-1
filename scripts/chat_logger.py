"""chat_logger.py — log chat interactions to Supabase for analytics and debugging.

Credentials come from the environment only. Logging is best-effort: every
function returns a safe value and never raises.
"""

import os

import httpx
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.environ.get("SUPABASE_URL", "").rstrip("/")
SUPABASE_SERVICE_KEY = os.environ.get("SUPABASE_SERVICE_KEY", "")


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
) -> bool:
    """Insert one row into chat_logs. Returns True on success, False otherwise."""
    if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
        return False
    try:
        payload = {
            "session_id": session_id,
            "question": question,
            "answer": answer,
            "latency_ms": latency_ms,
            "language": language,
        }
        if confidence is not None:
            payload["confidence"] = confidence
        response = httpx.post(
            SUPABASE_URL + "/rest/v1/chat_logs",
            headers=_headers(),
            json=payload,
            timeout=10,
        )
        return response.status_code in (200, 201)
    except Exception:
        return False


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
