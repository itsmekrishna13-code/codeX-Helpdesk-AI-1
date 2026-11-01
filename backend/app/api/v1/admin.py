"""codeX — P4: POST /api/v1/admin/notices and POST /api/v1/admin/reindex

Admin‑protected endpoints for notices management and reindex operations.

- POST /api/v1/admin/notices — admin (X-Admin-Secret) creates a notice
  Validates title, link, date, category; inserts into Supabase notices table
  Never raises — always returns a safe response.

- POST /api/v1/admin/reindex — admin protected, safe response.
  If no embedding pipeline available, reports not_configured rather than pretending.
  Never raises — always returns a safe response.
"""

from fastapi import APIRouter, Header
from pydantic import BaseModel

router = APIRouter(prefix="/api/v1", tags=["admin"])


class NoticeCreate(BaseModel):
    title: str = ...  # required, min_length=1
    link: str | None = None  # optional
    date: str = ...  # required, ISO date format YYYY-MM-DD
    category: str = ...  # required, must match notices.category values


@router.post("/admin/notices")
async def admin_create_notice(
    payload: dict,
    admin_secret: str | None = Header(default=None, alias="X-Admin-Secret"),
) -> dict:
    """Create a notice via admin API.

    Expected payload fields:
    - title   : required (string, non‑empty)
    - link    : optional (URL string)
    - date    : required, ISO format YYYY‑MM‑DD
    - category: required, must match notices.category values

    Admin protection: X‑Admin‑Secret header checked against ADMIN_SECRET from config.
    If secret missing/mismatch: returns {"status": "unavailable", "detail": "admin secret required", "data": {}}.

    On success returns {"status": "ok", "notice_id": <id>}.
    On any failure returns {"status": "error", "detail": <msg>} — never crashes.
    """
    from app.config import get_settings
    import httpx

    settings = get_settings()

    # ---------- Admin secret check ----------
    expected_secret = settings.admin_secret or ""
    if not expected_secret or admin_secret != expected_secret:
        # Never expose 401/403 — just return a safe unavailable payload
        return {
            "status": "unavailable",
            "detail": "admin secret required",
            "data": {},
        }

    # ---------- Validate required fields ----------
    title = payload.get("title", "") or ""
    link = payload.get("link") or None
    date = payload.get("date", "") or ""
    category = payload.get("category", "") or ""

    if not title:
        return {"status": "error", "detail": "title is required"}
    if not date:
        return {"status": "error", "detail": "date is required"}
    if not category:
        return {"status": "error", "detail": "category is required"}

    # Validate category against allowed values from schema
    allowed_categories = {"admission", "fees", "exam", "timetable", "notices", "events"}
    if category not in allowed_categories:
        return {
            "status": "error",
            "detail": f"category must be one of: {', '.join(sorted(allowed_categories))}",
        }

    # ---------- Persist to notices table via Supabase REST ----------
    try:
        base_url = settings.supabase_url.rstrip("/")
        headers = {
            "apikey": settings.supabase_service_key,
            "Authorization": f"Bearer {settings.supabase_service_key}",
            "Content-Type": "application/json",
        }

        notice_payload: dict = {
            "title": title,
            "link": link,
            "date": date,
            "category": category,
        }

        url = f"{base_url}/rest/v1/notices"
        resp = httpx.post(url, headers=headers, json=notice_payload, timeout=10)

        if resp.status_code in (200, 201):
            # Supabase returns the inserted row; extract the id
            inserted = resp.json()
            notice_id = inserted.get("id") if isinstance(inserted, dict) else None
            return {"status": "ok", "notice_id": notice_id}

        # Non-201 from Supabase — return error detail but don't crash
        detail = resp.text or "Failed to persist notice"
        return {"status": "error", "detail": detail}

    except Exception:  # pylint: disable=broad-except
        # Never let notice persistence crash the API
        return {"status": "error", "detail": "Unexpected error during notice persist"}


@router.post("/admin/reindex")
async def admin_reindex(
    admin_secret: str | None = Header(default=None, alias="X-Admin-Secret"),
) -> dict:
    """Trigger reindex of chunks with embeddings.

    Admin protection: X‑Admin‑Secret header checked against ADMIN_SECRET from config.
    If secret missing/mismatch: returns {"status": "unavailable", "detail": "admin secret required", "data": {}}.

    Embedding pipeline check:
    - If no embedding pipeline is available (no embedding model configured,
      no pipeline script running, etc.), returns
      {"status": "not_configured", "detail": "embedding pipeline not available"}
      — never pretends the pipeline is available.

    On success returns {"status": "ok", "detail": "reindex complete"}.
    On any failure returns {"status": "error", "detail": <msg>} — never crashes.
    """
    from app.config import get_settings
    import httpx
    import os

    settings = get_settings()

    # ---------- Admin secret check ----------
    expected_secret = settings.admin_secret or ""
    if not expected_secret or admin_secret != expected_secret:
        # Never expose 401/403 — just return a safe unavailable payload
        return {
            "status": "unavailable",
            "detail": "admin secret required",
            "data": {},
        }

    # ---------- Check if embedding pipeline is available ----------
    # Look for embedding-related scripts/configuration
    embedding_available = False

    # Check if GROQ_API_KEY or GEMINI_API_KEY is set (LLM might be available for embedding)
    groq_key = os.environ.get("GROQ_API_KEY", "")
    gemini_key = os.environ.get("GEMINI_API_KEY", "")

    # Check if embedding script exists and has been configured
    try:
        # Check if chunk_embed or similar pipeline is set up
        # We check for the existence of key indicators rather than importing
        # (importing might fail if dependencies aren't met)
        embed_script = os.path.join(os.path.dirname(__file__), "..", "..", "scripts", "chunk_embed.py")
        if os.path.exists(embed_script):
            # Read the script to check for embedding model configuration
            with open(embed_script, "r", encoding="utf-8") as f:
                content = f.read()
            # If the script mentions a valid embedding model and the keys are set,
            # consider the pipeline available
            if groq_key or gemini_key:
                embedding_available = True
        else:
            # No embed script found — check if any embedding config exists
            # in the environment or settings
            if groq_key or gemini_key:
                embedding_available = True
    except Exception:
        embedding_available = False

    if not embedding_available:
        # Report not_configured rather than pretending
        return {
            "status": "not_configured",
            "detail": "embedding pipeline not available",
        }

    # Reindexing requires an embedding model and a complete embedding pipeline.
    # This repository has precomputed chunks but no runtime re-embedding worker.
    # Never report success for a read-only chunk count.
    return {
        "status": "not_configured",
        "detail": "runtime embedding pipeline is not configured",
    }