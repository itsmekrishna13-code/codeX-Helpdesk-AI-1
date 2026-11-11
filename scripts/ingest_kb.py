"""ingest_kb.py — idempotently load backend/data/kb.json into the Supabase chunks table.

Each knowledge-base record becomes one chunk whose content starts with a
deterministic marker: "[KB: <id>] ...". Re-running the script skips chunks that
already carry the same marker, so the load is idempotent.

Usage:
    py scripts/ingest_kb.py

The backend reads Supabase credentials from backend/.env via dotenv.
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import httpx
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / "backend" / ".env")

SUPABASE_URL = os.environ.get("SUPABASE_URL", "").rstrip("/")
SUPABASE_SERVICE_KEY = os.environ.get("SUPABASE_SERVICE_KEY", "")
KB_PATH = ROOT / "backend" / "data" / "kb.json"

HEADERS = {
    "apikey": SUPABASE_SERVICE_KEY,
    "Authorization": "Bearer " + SUPABASE_SERVICE_KEY,
    "Content-Type": "application/json",
    "Prefer": "return=representation",
}

ALLOWED_CATEGORIES = (
    "courses",
    "admission",
    "fees",
    "faculty",
    "faculty_individual",
    "notices",
    "events",
    "campus",
    "sports",
    "facilities",
)

MARKER_PREFIX = "[KB: "


def _get(path: str, params: dict | None = None) -> httpx.Response:
    return httpx.get(
        SUPABASE_URL + path,
        headers=HEADERS,
        params=params,
        timeout=30,
    )


def _post(path: str, body: dict) -> httpx.Response:
    return httpx.post(
        SUPABASE_URL + path,
        headers=HEADERS,
        json=body,
        timeout=30,
    )


def _fetch_chunks() -> tuple[int, set[str]]:
    """Return (total_count, set_of_content_markers) for existing chunks."""
    total = 0
    markers: set[str] = set()
    page_size = 200
    offset = 0
    while True:
        response = _get(
            "/rest/v1/chunks",
            params={
                "select": "content",
                "limit": str(page_size),
                "offset": str(offset),
            },
        )
        response.raise_for_status()
        batch = response.json()
        if not batch:
            break
        total += len(batch)
        for row in batch:
            content = row.get("content") or ""
            if content.startswith(MARKER_PREFIX):
                markers.add(content)
        offset += page_size
        if len(batch) < page_size:
            break
    return total, markers


def _fetch_documents() -> dict[tuple[str, str], int]:
    """Return {(title, category): document_id} for existing documents."""
    documents: dict[tuple[str, str], int] = {}
    page_size = 200
    offset = 0
    while True:
        response = _get(
            "/rest/v1/documents",
            params={
                "select": "id,title,category",
                "limit": str(page_size),
                "offset": str(offset),
            },
        )
        response.raise_for_status()
        batch = response.json()
        if not batch:
            break
        for row in batch:
            key = ((row.get("title") or ""), (row.get("category") or ""))
            documents[key] = int(row.get("id"))
        offset += page_size
        if len(batch) < page_size:
            break
    return documents


def _ensure_document(title: str, category: str) -> int:
    """Return document id for (title, category), creating it when missing."""
    documents = _fetch_documents()
    key = (title, category)
    if key in documents:
        return documents[key]
    response = _post(
        "/rest/v1/documents",
        {
            "title": title,
            "source_link": "college-website",
            "category": category,
            "version": 1,
        },
    )
    if response.status_code != 201:
        raise RuntimeError(f"document insert failed: {response.status_code} {response.text[:200]}")
    data = response.json()
    document_id = None
    if isinstance(data, list) and data and isinstance(data[0], dict):
        document_id = data[0].get("id")
    elif isinstance(data, dict):
        document_id = data.get("id")
    if document_id is None:
        raise RuntimeError("document insert returned no id")
    documents[key] = int(document_id)
    return int(document_id)


def _embed_text(text: str) -> list[float]:
    \"\"\"Compute a real 768-dim embedding (gemini-embedding-001, RETRIEVAL_DOCUMENT).

    Returns [] on failure so callers can decide to skip the insert rather than
    writing a zero placeholder.
    \"\"\"
    import os
    import httpx
    key = os.environ.get("GEMINI_API_KEY", "")
    base = (os.environ.get("GEMINI_EMBED_URL")
            or "https://generativelanguage.googleapis.com/v1beta").rstrip("/")
    model = os.environ.get("GEMINI_EMBED_MODEL", "gemini-embedding-001")
    if not key or not text:
        return []
    try:
        resp = httpx.post(
            base + "/models/" + model + ":embedContent",
            json={"model": "models/" + model,
                  "content": {"parts": [{"text": text}]},
                  "taskType": "RETRIEVAL_DOCUMENT",
                  "outputDimensionality": 768},
            headers={"x-goog-api-key": key},
            timeout=30,
        )
        if resp.status_code != 200:
            return []
        raw = resp.json().get("embedding")
        vals = raw.get("values") if isinstance(raw, dict) else raw
        if isinstance(vals, list) and len(vals) == 768:
            return vals
    except Exception:
        return []
    return []


def _insert_chunk(document_id: int, content: str, category: str) -> bool:
    embedding = _embed_text(content)
    if not embedding:
        # Never write a zero placeholder over (or instead of) a real vector.
        print("  skip chunk: embedding unavailable (no zero placeholder written)")
        return False
    response = _post(
        "/rest/v1/chunks",
        {
            "document_id": document_id,
            "content": content,
            "embedding": embedding,
            "language": "en",
            "category": category,
        },
    )
    return response.status_code == 201


def _upsert_with_retry(document_id: int, content: str, category: str) -> bool:
    for attempt in range(3):
        try:
            ok = _insert_chunk(document_id, content, category)
            if ok:
                return True
        except Exception:
            ok = False
        if attempt < 2:
            time.sleep(0.5)
    return False


def main() -> int:
    if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
        print("ERROR: SUPABASE_URL and SUPABASE_SERVICE_KEY must be set")
        return 1

    kb = json.loads(KB_PATH.read_text(encoding="utf-8"))
    if not isinstance(kb, list):
        print("ERROR: kb.json must contain a JSON array of records")
        return 1

    records = []
    seen_ids = set()
    for record in kb:
        if not isinstance(record, dict):
            print("ERROR: kb.json entries must be objects")
            return 1
        for field in ("id", "category", "title", "text"):
            if not record.get(field):
                print(f"ERROR: kb record missing field {field}: {record}")
                return 1
        if record["category"] not in ALLOWED_CATEGORIES:
            print(f"ERROR: unknown kb category {record['category']}")
            return 1
        if record["id"] in seen_ids:
            print(f"ERROR: duplicate kb id {record['id']}")
            return 1
        seen_ids.add(record["id"])
        records.append(record)

    before_total, markers_before = _fetch_chunks()
    print(f"KB records: {len(records)}")
    print(f"Chunks before: {before_total}")
    print(f"KB markers already present: {len(markers_before)}")

    inserted = 0
    failed = []
    for record in records:
        content = f"[KB: {record['id']}] {record['text']}"
        if content in markers_before:
            print(f"SKIP (already ingested): {record['id']}")
            continue
        document_id = _ensure_document(record["title"], record["category"])
        if _upsert_with_retry(document_id, content, record["category"]):
            inserted += 1
            markers_before.add(content)
            print(f"INSERTED: {record['id']} -> doc {document_id}")
        else:
            failed.append(record["id"])

    after_total, markers_after = _fetch_chunks()
    print(f"Inserted: {inserted} failed: {len(failed)}")
    print(f"Chunks after: {after_total}")
    print(f"KB markers now present: {len(markers_after)}")

    if failed:
        print("FAILED IDS:", failed)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
