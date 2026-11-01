"""ocr_pdf.py — scanned PDF pages -> PNG -> Gemini vision se text nikaalo.

Usage: py ..\\scripts\\ocr_pdf.py <raw_pdf_slug>   (fees-structure jaisa)
Output: backend/data/clean/<slug>-ocr.txt
PyMuPDF (fitz) rendering + Gemini 2.0 flash vision. Tabs of tables -> markdown.
"""

from __future__ import annotations

import base64
import sys
from pathlib import Path

import fitz  # PyMuPDF
import httpx
from dotenv import load_dotenv  # pydantic-settings already pulls .env; yahan manual padhna easy
import os

RAW_DIR = Path(__file__).resolve().parent.parent / "backend" / "data" / "raw"
CLEAN_DIR = RAW_DIR.parent / "clean"

API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"

PROMPT = (
    "Transcribe ALL text from this scanned college document page. "
    "Keep tables as markdown tables. Preserve numbers exactly. "
    "Output ONLY the transcription, no commentary."
)


def get_gemini_key() -> str:
    for env_file in (RAW_DIR.parent.parent / ".env", RAW_DIR.parent / ".env"):
        if env_file.exists():
            load_dotenv(env_file, override=False)
    return os.environ.get("GEMINI_API_KEY", "")


def ocr_page(client: httpx.Client, key: str, png: bytes) -> str:
    b64 = base64.b64encode(png).decode()
    body = {
        "contents": [
            {"parts": [
                {"text": PROMPT},
                {"inline_data": {"mime_type": "image/png", "data": b64}},
            ]}
        ]
    }
    resp = client.post(API_URL, params={"key": key}, json=body, timeout=90)
    resp.raise_for_status()
    data = resp.json()
    return data["candidates"][0]["content"]["parts"][0]["text"].strip()


def main() -> None:
    slug = sys.argv[1] if len(sys.argv) > 1 else "fees-structure"
    key = get_gemini_key()
    if not key:
        sys.exit("GEMINI_API_KEY nahi mila (.env check karo)")

    pdf_path = RAW_DIR / f"{slug}.pdf"
    out_path = CLEAN_DIR / f"{slug}-ocr.txt"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    doc = fitz.open(pdf_path)
    print(f"{slug}: {len(doc)} pages, OCR shuru...")
    chunks: list[str] = []
    with httpx.Client() as client:
        for i, page in enumerate(doc):
            pix = page.get_pixmap(dpi=150)
            png = pix.tobytes("png")
            for attempt in (1, 2, 3):
                try:
                    text = ocr_page(client, key, png)
                    break
                except Exception as exc:
                    if attempt == 3:
                        text = f"[OCR failed: {exc}]"
                    else:
                        import time
                        time.sleep(2 * attempt)
            chunks.append(f"--- Page {i + 1} ---\n{text}")
            print(f"  page {i + 1:2d}/{len(doc)} ok ({len(text):,} chars)")

    out_path.write_text("\n\n".join(chunks), encoding="utf-8")
    print(f"Done -> {out_path}")


if __name__ == "__main__":
    main()
