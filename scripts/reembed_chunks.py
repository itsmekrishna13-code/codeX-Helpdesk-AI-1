"""reembed_chunks.py — re-embed every Supabase chunk with the correct model.

Why this exists
---------------
The chunks stored in Supabase carry `[0.0] * 768` placeholder embeddings
(scripts/db_insert.py:105, scripts/ingest_kb.py:164). The query side uses
`gemini-embedding-001` with `outputDimensionality=768` and
`taskType=RETRIEVAL_QUERY`, so the stored vectors MUST be produced by the
same model with `taskType=RETRIEVAL_DOCUMENT` and the same 768 dimensions.
Until this script runs, `match_chunks()` returns 0 rows (cosine similarity is
undefined for the zero vectors) and hybrid retrieval degrades to lexical.

Usage
-----
    py scripts/reembed_chunks.py            # dry run: prints what it would do
    py scripts/reembed_chunks.py --apply    # actually PATCHes every chunk

Idempotent: chunks whose embedding is already non-zero are skipped unless
--force is given. Batched (BATCH_SIZE per request) with exponential backoff
on 429/5xx. Never deletes data; only PATCHes the `embedding` column.

Do NOT run against production without confirming first.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from dotenv import load_dotenv
load_dotenv(ROOT / "backend" / ".env")

import httpx

SUPABASE_URL = os.environ.get("SUPABASE_URL", "").rstrip("/")
SUPABASE_SERVICE_KEY = os.environ.get("SUPABASE_SERVICE_KEY", "")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
GEMINI_EMBED_URL = (os.environ.get("GEMINI_EMBED_URL")
                    or "https://generativelanguage.googleapis.com/v1beta").rstrip("/")
EMBEDDING_MODEL = os.environ.get("GEMINI_EMBED_MODEL", "gemini-embedding-001")
EMBEDDING_DIM = 768
BATCH_SIZE = 32
MAX_RETRIES = 5


def _headers() -> dict:
    return {"apikey": SUPABASE_SERVICE_KEY,
            "Authorization": "Bearer " + SUPABASE_SERVICE_KEY,
            "Content-Type": "application/json"}


def _embed_one(text: str) -> list[float] | None:
    url = f"{GEMINI_EMBED_URL}/models/{EMBEDDING_MODEL}:embedContent"
    payload = {"model": f"models/{EMBEDDING_MODEL}",
               "content": {"parts": [{"text": text}]},
               "taskType": "RETRIEVAL_DOCUMENT",
               "outputDimensionality": EMBEDDING_DIM}
    for attempt in range(MAX_RETRIES):
        try:
            resp = httpx.post(url, json=payload,
                              headers={"x-goog-api-key": GEMINI_API_KEY}, timeout=30)
            if resp.status_code == 200:
                raw = resp.json().get("embedding")
                vals = raw.get("values") if isinstance(raw, dict) else raw
                if isinstance(vals, list) and len(vals) == EMBEDDING_DIM:
                    return vals
            if resp.status_code in (429, 500, 502, 503, 504):
                time.sleep(2 ** attempt)
                continue
            return None
        except Exception:
            time.sleep(2 ** attempt)
    return None


def _fetch_chunks(limit: int = 1000, offset: int = 0) -> list[dict]:
    resp = httpx.get(f"{SUPABASE_URL}/rest/v1/chunks",
                     headers=_headers(),
                     params={"select": "id,content,embedding",
                             "limit": str(limit), "offset": str(offset)},
                     timeout=60)
    resp.raise_for_status()
    return resp.json() if isinstance(resp.json(), list) else []


def _is_zero(vec) -> bool:
    if not isinstance(vec, list) or len(vec) != EMBEDDING_DIM:
        return True
    return all(v == 0 for v in vec)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true",
                    help="actually PATCH chunks (default is dry run)")
    ap.add_argument("--force", action="store_true",
                    help="re-embed even chunks that already have a vector")
    ap.add_argument("--limit", type=int, default=0,
                    help="process at most N chunks (0 = all)")
    args = ap.parse_args()

    if not (SUPABASE_URL and SUPABASE_SERVICE_KEY and GEMINI_API_KEY):
        print("ERROR: SUPABASE_URL / SUPABASE_SERVICE_KEY / GEMINI_API_KEY required")
        return 2

    # Count
    total = 0
    offset = 0
    todo: list[dict] = []
    while True:
        batch = _fetch_chunks(1000, offset)
        if not batch:
            break
        for row in batch:
            emb = row.get("embedding")
            if isinstance(emb, str):
                try:
                    emb = json.loads(emb)
                except Exception:
                    emb = None
            if args.force or _is_zero(emb):
                todo.append(row)
        total += len(batch)
        if len(batch) < 1000:
            break
        offset += 1000

    if args.limit:
        todo = todo[: args.limit]

    print(f"scanned={total}  to_embed={len(todo)}  apply={args.apply}  force={args.force}")
    if not args.apply:
        print("dry run: re-run with --apply to PATCH")
        return 0

    done = 0
    failed = 0
    for i, row in enumerate(todo, 1):
        cid = row["id"]
        text = row.get("content") or ""
        vec = _embed_one(text)
        if vec is None:
            failed += 1
            print(f"[{i}/{len(todo)}] id={cid} FAILED to embed")
            continue
        # PATCH
        for attempt in range(MAX_RETRIES):
            try:
                resp = httpx.patch(
                    f"{SUPABASE_URL}/rest/v1/chunks",
                    headers={**_headers(), "Prefer": "return=minimal"},
                    params={"id": f"eq.{cid}"},
                    json={"embedding": vec},
                    timeout=30,
                )
                if resp.status_code in (200, 204):
                    done += 1
                    print(f"[{i}/{len(todo)}] id={cid} OK")
                    break
                if resp.status_code in (429, 500, 502, 503, 504):
                    time.sleep(2 ** attempt)
                    continue
                print(f"[{i}/{len(todo)}] id={cid} PATCH {resp.status_code}: {resp.text[:120]}")
                failed += 1
                break
            except Exception as exc:
                time.sleep(2 ** attempt)
                if attempt == MAX_RETRIES - 1:
                    print(f"[{i}/{len(todo)}] id={cid} PATCH error: {exc!r}")
                    failed += 1
        # gentle pacing
        if i % BATCH_SIZE == 0:
            time.sleep(1)

    print(f"done={done}  failed={failed}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
