"""anonymize_chunks.py — replace institution-identifying strings in stored chunks.

The submission must never expose the real institution. This script rewrites the
`chunks.content` rows in Supabase, keeping a local backup first.

Usage:
    py scripts/anonymize_chunks.py --dry-run
    py scripts/anonymize_chunks.py --apply

The backup is written to backend/data/raw/ (git-ignored).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

import httpx
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / "backend" / ".env")

SUPABASE_URL = os.environ.get("SUPABASE_URL", "").rstrip("/")
SUPABASE_SERVICE_KEY = os.environ.get("SUPABASE_SERVICE_KEY", "")
BACKUP_PATH = ROOT / "backend" / "data" / "raw" / "_chunks_backup_before_anonymize.json"

# Order matters: domains/pins/specific phrases FIRST, generic "Birla"/"Kalyan"
# LAST — otherwise the generic rules corrupt the domain rules
# (e.g. "bkbirlacollegekalyan" -> "bkSamplecollegethecampusarea").
REPLACEMENTS: list[tuple[str, str]] = [
    ("bkbirlacollegekalyan.com", "example.edu"),
    ("bkbirlacollegekalyan", "example"),
    ("bkbck.edu.in", "example.edu"),
    ("bkbck", "example"),
    ("BKBCK", "Sample University"),
    ("BKBC", "Sample University"),
    ("bkbc", "Sample University"),
    ("421304", "000000"),
    # Corrupted rows written by the previous run (generic rule ran too early):
    ("www.bkSamplecollegethecampusarea.com", "www.example.edu"),
    ("bkSamplecollegethecampusarea", "example"),
    ("bkSamplecollegethe campus area", "example"),
    ("Samplecollegethecampusarea", "example"),
    ("Samplecollegethe campus area", "example"),
    ("Pujya Shri B. K. Birla ji and Pujya Smt. Sarala ji Birla", "its founding trustees"),
    ("Pujya Shri B.K. Birla ji and Pujya Smt. Sarala ji Birla", "its founding trustees"),
    ("B. K. Birla College of Arts, Science & Commerce", "Sample University"),
    ("B. K. Birla College of Arts, Science and Commerce", "Sample University"),
    ("B.K. Birla College of Arts, Science & Commerce", "Sample University"),
    ("B.K. Birla College of Arts, Science and Commerce", "Sample University"),
    ("B. K. Birla College", "Sample University"),
    ("B.K. Birla College", "Sample University"),
    ("B.K.Birla College", "Sample University"),
    ("Birla College", "Sample University"),
    ("B. K. Birla Institutes", "Sample University"),
    ("B.K. Birla Institutes", "Sample University"),
    ("B. K. Birla Public School", "the campus school"),
    ("B.K. Birla Public School", "the campus school"),
    ("B K Birla College", "Sample University"),
    ("B K Sample University", "Sample University"),
    ("B. K. Birla", "Sample University"),
    ("B.K. Birla", "Sample University"),
    ("Birla", "Sample University"),
    ("Kalyan Citizens' Education Society", "the founding education society"),
    ("Kalyan Citizens\u2019 Education Society", "the founding education society"),
    ("Kalyan Citizens Education Society", "the founding education society"),
    (", Kalyan", ""),
    ("Kalyan", "the campus area"),
]


def anonymize(text: str) -> str:
    """Apply the replacement table, collapsing whitespace artifacts afterwards."""
    result = text
    for needle, replacement in REPLACEMENTS:
        result = re.sub(re.escape(needle), lambda _m, r=replacement: r, result, flags=re.IGNORECASE)
    result = re.sub(r"[ \t]{2,}", " ", result)
    result = re.sub(r"\n{3,}", "\n\n", result)
    return result


def headers() -> dict:
    return {
        "apikey": SUPABASE_SERVICE_KEY,
        "Authorization": "Bearer " + SUPABASE_SERVICE_KEY,
        "Content-Type": "application/json",
        "Prefer": "return=minimal",
    }


def fetch_all_chunks() -> list[dict]:
    rows: list[dict] = []
    page_size = 200
    offset = 0
    while True:
        response = httpx.get(
            SUPABASE_URL + "/rest/v1/chunks",
            headers=headers(),
            params={
                "select": "id,content,category",
                "order": "id.asc",
                "limit": str(page_size),
                "offset": str(offset),
            },
            timeout=30,
        )
        response.raise_for_status()
        batch = response.json()
        if not batch:
            break
        rows.extend(batch)
        offset += page_size
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description="Anonymize stored chunk content")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--dry-run", action="store_true", help="report changes without writing")
    group.add_argument("--apply", action="store_true", help="write changes to Supabase")
    args = parser.parse_args()

    if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
        print("ERROR: SUPABASE_URL and SUPABASE_SERVICE_KEY must be set")
        return 1

    rows = fetch_all_chunks()
    print(f"Fetched {len(rows)} chunks")

    changed = []
    for row in rows:
        original = row.get("content") or ""
        cleaned = anonymize(original)
        if cleaned != original:
            changed.append({"id": row["id"], "content": cleaned})

    print(f"Rows needing change: {len(changed)}")
    if args.dry_run:
        for item in changed[:3]:
            print("--- preview ---")
            print(item["content"][:300].replace("\n", " | "))
        return 0

    BACKUP_PATH.parent.mkdir(parents=True, exist_ok=True)
    original_rows = [
        {"id": r["id"], "content": r.get("content") or "", "category": r.get("category")}
        for r in rows
    ]
    BACKUP_PATH.write_text(
        json.dumps(original_rows, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    print(f"Backup written: {BACKUP_PATH}")

    updated = 0
    failed = 0
    for index, item in enumerate(changed, 1):
        for attempt in range(3):
            try:
                response = httpx.patch(
                    SUPABASE_URL + "/rest/v1/chunks",
                    headers=headers(),
                    params={"id": "eq." + str(item["id"])},
                    json={"content": item["content"]},
                    timeout=30,
                )
                if response.status_code in (200, 204):
                    updated += 1
                    break
                if attempt == 2:
                    failed += 1
            except Exception:
                if attempt == 2:
                    failed += 1
                time.sleep(0.5)
        if index % 50 == 0:
            print(f"  progress {index}/{len(changed)} updated={updated} failed={failed}")

    print(f"DONE updated={updated} failed={failed} total={len(changed)}")
    return 0 if failed == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
