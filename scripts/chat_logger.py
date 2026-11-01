"""chat_logger.py — log chat interactions to Supabase for analytics and debugging."""

import os
from dotenv import load_dotenv
import httpx

load_dotenv(r"D:\Srujan hackathon\codeX\backend\.env")

SUPABASE_URL = os.environ.get("SUPABASE_URL", "https://ryazssfoxclwktbaohtq.supabase.co")
SUPABASE_SERVICE_KEY = os.environ.get(
    "SUPABASE_SERVICE_KEY",
    "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InJ5YXpzc2ZveGNsd2t0YmFvaHRxIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc5MzQ1MjgxOCwiZXhwIjoyMTA5MDI4ODE4fQ.zdQqI8ZWgE0y2ZbM4PKo3ajzifsmbS0os7TlYh0W-hc",
)

headers = {
    "apikey": SUPABASE_SERVICE_KEY,
    "Authorization": "Bearer " + SUPABASE_SERVICE_KEY,
    "Content-Type": "application/json",
}


def log_chat(session_id: str, question: str, answer: str, latency_ms: int, language: str = "en", confidence: float = None) -> bool:
    """Insert one row into chat_logs table via Supabase REST API. Returns True on success, False on failure (never raises)."""
    try:
        payload = {"session_id": session_id, "question": question, "answer": answer, "latency_ms": latency_ms, "language": language}
        if confidence is not None:
            payload["confidence"] = confidence
        resp = httpx.post(SUPABASE_URL + "/rest/v1/chat_logs", headers=headers, json=payload, timeout=10)
        return resp.status_code in (200, 201)
    except Exception:
        return False


def get_recent_logs(limit: int = 20) -> list[dict]:
    """Fetch recent chat logs ordered by created_at desc. Returns list of dicts (empty list on failure)."""
    try:
        resp = httpx.get(SUPABASE_URL + "/rest/v1/chat_logs", headers=headers, params={"select": "*", "order": "created_at.desc", "limit": str(limit)}, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            return data if data else []
    except Exception:
        pass
    return []


def get_logs_by_session(session_id: str) -> list[dict]:
    """Fetch all chat logs for a given session. Returns list of dicts (empty list on failure)."""
    try:
        resp = httpx.get(SUPABASE_URL + "/rest/v1/chat_logs", headers=headers, params={"select": "*", "session_id": "eq." + session_id, "order": "created_at.desc"}, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            return data if data else []
    except Exception:
        pass
    return []


if __name__ == "__main__":
    print("Chat logger module loaded OK")
    print("log_chat test: " + str(log_chat(session_id="test_001", question="How do I reset my password?", answer="Use the Forgot Password link on the login page.", latency_ms=245, language="en", confidence=0.92)))
    print("get_recent_logs test: " + str(len(get_recent_logs(limit=5))) + " logs found")
    print("get_logs_by_session test: " + str(len(get_logs_by_session(session_id="test_001"))) + " logs found")