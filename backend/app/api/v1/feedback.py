"""codeX — P4: POST /api/v1/feedback

Validate session_id, question, answer, rating/thumbs and persist
to the `feedback` table via Supabase REST.

Never raises — always returns a safe response.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/v1", tags=["feedback"])


class FeedbackRequest(BaseModel):
    """Validated feedback payload from the frontend."""

    session_id: str = ...  # required, min_length=1
    question: str = ...    # required, min_length=1
    answer: str = ...      # required, min_length=1
    rating: str = ...      # required, must be 'up' or 'down'
    comment: str | None = None  # optional


@router.post("/feedback")
async def submit_feedback(payload: dict) -> dict:
    """Submit feedback for a chat interaction.

    Expected payload fields:
    - session_id  : user session identifier
    - question    : the original user question
    - answer      : the answer that was shown
    - rating      : 'up' or 'down'
    - comment     : optional free-text comment

    Persists one row into the `feedback` table via the Supabase REST API.
    On success returns ``{"status": "ok", "feedback_id": <id>}``.
    On any failure returns ``{"status": "error", "detail": <msg>}`` —
    never crashes the app.
    """
    from app.config import get_settings
    import httpx

    # ---------- Validate required fields ----------
    session_id = payload.get("session_id", "") or ""
    question = payload.get("question", "") or ""
    answer = payload.get("answer", "") or ""
    rating = payload.get("rating", "") or ""

    if not session_id:
        return {"status": "error", "detail": "session_id is required"}
    if not question:
        return {"status": "error", "detail": "question is required"}
    if not answer:
        return {"status": "error", "detail": "answer is required"}
    if rating not in ("up", "down"):
        return {"status": "error", "detail": "rating must be 'up' or 'down'"}

    # ---------- Prefer the chat_log_id sent by the client ----------
    # The client knows exactly which logged answer it is rating, so an explicit
    # id is more reliable than a session+question lookup (and survives PII
    # redaction in the stored question).
    chat_log_id: int | None = None
    raw_id = payload.get("chat_log_id")
    if raw_id not in (None, ""):
        try:
            chat_log_id = int(raw_id)
        except (TypeError, ValueError):
            chat_log_id = None

    # ---------- Otherwise find matching chat_log_id ----------
    if chat_log_id is None:
        try:
            settings = get_settings()
            base_url = settings.supabase_url.rstrip("/")
            headers = {
                "apikey": settings.supabase_service_key,
                "Authorization": f"Bearer {settings.supabase_service_key}",
                "Content-Type": "application/json",
            }
            # Look for the most recent chat_log matching this session_id + question
            resp = httpx.get(
                f"{base_url}/rest/v1/chat_logs",
                headers=headers,
                params={"session_id": f"eq.{session_id}", "question": f"eq.{question}", "limit": "1", "order": "created_at.desc"},
                timeout=10,
            )
            if resp.status_code == 200:
                data = resp.json()
                if data and isinstance(data, list) and len(data) > 0:
                    chat_log_id = data[0]["id"]
        except Exception:
            pass  # chat_log lookup is best-effort; never blocks feedback persist

    # ---------- Persist to feedback table ----------
    if chat_log_id is None:
        return {"status": "error", "detail": "chat log not found for this session and question"}

    payload_db: dict = {
        "chat_log_id": chat_log_id,
        "rating": rating,
    }
    if payload.get("comment") is not None:
        payload_db["comment"] = payload["comment"]

    try:
        settings = get_settings()
        base_url = settings.supabase_url.rstrip("/")
        headers = {
            "apikey": settings.supabase_service_key,
            "Authorization": f"Bearer {settings.supabase_service_key}",
            "Content-Type": "application/json",
            # Without this Supabase answers 201 with an empty body, so the id
            # could not be read back (json() would raise).
            "Prefer": "return=representation",
        }
        url = f"{base_url}/rest/v1/feedback"
        resp = httpx.post(url, headers=headers, json=payload_db, timeout=10)

        if resp.status_code in (200, 201):
            # Supabase returns the inserted row; extract the id
            try:
                inserted = resp.json()
            except ValueError:
                inserted = None
            if isinstance(inserted, list) and inserted:
                inserted = inserted[0]
            fdb_id = inserted.get("id") if isinstance(inserted, dict) else None
            return {"status": "ok", "feedback_id": fdb_id}

        # Non-201 from Supabase — return error detail but don't crash
        detail = resp.text or "Failed to persist feedback"
        return {"status": "error", "detail": detail}

    except Exception:  # pylint: disable=broad-except
        # Never let feedback persistence crash the API
        return {"status": "error", "detail": "Unexpected error during feedback persist"}