"""codeX — P4: GET /api/v1/analytics

Admin‑protected endpoint that aggregates chat_logs and feedback data
without exposing any secrets.

- If ``ADMIN_SECRET`` is not set OR the provided header does not match,
  returns a safe "unavailable" payload (never 401/403).
- Aggregates only: counts, breakdowns — no raw chat content leaks.
- Falls back to empty aggregates on any error.
"""

from fastapi import APIRouter, Header, HTTPException

router = APIRouter(prefix="/api/v1", tags=["analytics"])


@router.get("/analytics")
async def get_analytics(
    admin_secret: str | None = Header(default=None, alias="X-Admin-Secret"),
) -> dict:
    """Return aggregated analytics from chat_logs and feedback.

    Admin protection:
    - Reads the expected secret from ``app.config.get_settings().admin_secret``.
    - If the secret is unset OR the ``X-Admin-Secret`` header does not match,
      returns ``{"status": "unavailable", "detail": "admin secret required",
      "data": {}}`` — **never** a 401/403 so the caller can degrade gracefully.

    On success returns aggregated counts keyed by language, rating, etc.
    On any error returns empty aggregates.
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

    # ---------- Build Supabase headers ----------
    base_url = settings.supabase_url.rstrip("/")
    headers = {
        "apikey": settings.supabase_service_key,
        "Authorization": f"Bearer {settings.supabase_service_key}",
        "Content-Type": "application/json",
    }

    # Fetch only aggregate-safe columns. Supabase returns an exact count through
    # Content-Range when Prefer: count=exact is requested.
    chat_total = 0
    languages: dict[str, int] = {}
    feedback_total = 0
    rating_breakdown = {"up": 0, "down": 0}
    try:
        count_headers = {**headers, "Prefer": "count=exact"}
        resp = httpx.get(
            f"{base_url}/rest/v1/chat_logs",
            headers=count_headers,
            params={"select": "language", "limit": "1000"},
            timeout=10,
        )
        if resp.status_code == 200:
            content_range = resp.headers.get("content-range", "")
            if "/" in content_range:
                chat_total = int(content_range.rsplit("/", 1)[1])
            for row in resp.json() if isinstance(resp.json(), list) else []:
                language = row.get("language") or "unknown"
                languages[language] = languages.get(language, 0) + 1
    except Exception:
        pass

    try:
        count_headers = {**headers, "Prefer": "count=exact"}
        resp = httpx.get(
            f"{base_url}/rest/v1/feedback",
            headers=count_headers,
            params={"select": "rating", "limit": "1000"},
            timeout=10,
        )
        if resp.status_code == 200:
            content_range = resp.headers.get("content-range", "")
            if "/" in content_range:
                feedback_total = int(content_range.rsplit("/", 1)[1])
            for row in resp.json() if isinstance(resp.json(), list) else []:
                rating = row.get("rating")
                if rating in rating_breakdown:
                    rating_breakdown[rating] += 1
    except Exception:
        pass

    return {
        "status": "ok",
        "data": {
            "chat_logs": {"total": chat_total, "languages": languages},
            "feedback": {"total": feedback_total, "rating_breakdown": rating_breakdown},
        },
    }