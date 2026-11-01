"""scrape_web.py — data_sources.py ki list se HTML pages + PDFs download karta hai.

Usage (backend folder se):
    py ..\\scripts\\scrape_web.py

Raw files save hongi: data/raw/<slug>.html / .pdf
By-design skips: login-gated portals, merit lists (personal data).
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).parent))
from data_sources import DATA_SOURCES  # noqa: E402

RAW_DIR = Path(__file__).resolve().parent.parent / "backend" / "data" / "raw"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) HelpdeskDataPipeline/0.1",
    "Accept-Language": "en-US,en;q=0.9,mr;q=0.8,hi;q=0.8",
}

DELAY_SEC = 1.0          # polite crawling
TIMEOUT_SEC = 30


def fetch(url: str) -> tuple[int, bytes]:
    resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT_SEC)
    return resp.status_code, resp.content


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    ok, fail = [], []

    for url, slug, _category, kind in DATA_SOURCES:
        out = RAW_DIR / f"{slug}.{ 'html' if kind == 'html' else 'pdf' }"
        if out.exists() and out.stat().st_size > 0:
            print(f"SKIP {slug:22s} (already)")
            ok.append(slug)
            continue
        try:
            code, content = fetch(url)
            looks_html = b"<html" in content[:2000].lower()
            if code == 200 and content and (looks_html if kind == "html" else True):
                out.write_bytes(content)
                print(f"OK   {slug:22s} {len(content):>9,} bytes")
                ok.append(slug)
            else:
                print(f"FAIL {slug:22s} HTTP {code}")
                fail.append(slug)
        except Exception as exc:  # network/timeout
            print(f"ERR  {slug:22s} {exc.__class__.__name__}: {exc}")
            fail.append(slug)
        time.sleep(DELAY_SEC)

    print(f"\nDone: {len(ok)} ok, {len(fail)} fail -> {RAW_DIR}")
    if fail:
        print("Failed slugs:", ", ".join(fail))


if __name__ == "__main__":
    main()
