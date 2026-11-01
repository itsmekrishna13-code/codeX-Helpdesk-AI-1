"""codeX — P4: GET /api/v1/notices

Safe pagination/filter for the `notices` table via Supabase REST.
Fallback to [] on any error — never exposes secrets or raises.
"""

from fastapi import APIRouter, Query, HTTPException

router = APIRouter(prefix="/api/v1", tags=["notices"])


@router.get("/notices")
async def get_notices(
    page: int = Query(1, ge=1, description="1-based page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    category: str | None = Query(
        None, description="Optional category filter (e.g. admission, fees, exam)"
    ),
) -> dict:
    """Return paginated notices from Supabase.

    - *page*: 1-based page number (default 1)
    - *limit*: items per page, 1..100 (default 10)
    - *category*: optional filter matching the notices.category column

    Returns a dict with ``notices`` list, page, limit, and total count.
    On any failure (network, auth, unexpected response) returns ``{"notices": [], "total": 0}``
    so the caller never crashes.
    """
    from app.config import get_settings
    import httpx

    settings = get_settings()

    # Build Supabase REST query
    base_url = settings.supabase_url.rstrip("/")
    url = f"{base_url}/rest/v1/notices"

    params: dict[str, str] = {
        "select": "*",
        "order": "date.desc",
        "limit": str(limit),
        "offset": str((page - 1) * limit),
    }
    if category is not None:
        params["category"] = f"eq.{category}"

    try:
        headers = {
            "apikey": settings.supabase_service_key,
            "Authorization": f"Bearer {settings.supabase_service_key}",
            "Content-Type": "application/json",
        }
        resp = httpx.get(url, headers=headers, params=params, timeout=10)

        if resp.status_code == 200:
            data = resp.json()
            # Supabase may return None for empty result sets
            notices = data if isinstance(data, list) else []
            return {"notices": notices, "page": page, "limit": limit, "total": len(notices)}

        # Non-200 from Supabase — fall back gracefully
        return {"notices": [], "page": page, "limit": limit, "total": 0}

    except Exception:  # pylint: disable=broad-except
        # Never let the endpoint crash; always return empty list fallback
        return {"notices": [], "page": page, "limit": limit, "total": 0}