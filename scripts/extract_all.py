"""extract_all.py — raw files -> clean text (data/clean/) + sources metadata.

- HTML: bs4 se nav/menu/footer hata ke main content
- PDF: pdfplumber (tables included, fees structure ke liye zaruri)
- Hygiene: email/phone strip (personal data never indexed)
- College name allowed (permission 2026-11-01)
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pdfplumber
from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).parent))
from data_sources import DATA_SOURCES  # noqa: E402

RAW_DIR = Path(__file__).resolve().parent.parent / "backend" / "data" / "raw"
CLEAN_DIR = RAW_DIR.parent / "clean"

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE_RE = re.compile(r"(?:\+?91[\s-]?)?[0-9]{10}\b|(?:0[0-9]{2,4}[\s-])?[0-9]{6,8}\b")
WHITESPACE_RE = re.compile(r"\n{3,}|[ \t]{2,}")

# html se hataane wale tags
STRIP_TAGS = ["script", "style", "nav", "header", "footer", "form", "iframe", "noscript"]


def clean_text(text: str) -> str:
    text = EMAIL_RE.sub("[contact-redacted]", text)
    text = PHONE_RE.sub("[contact-redacted]", text)
    text = WHITESPACE_RE.sub(lambda m: "\n\n" if m.group().startswith("\n") else " ", text)
    return text.strip()


def html_to_text(path: Path) -> str:
    soup = BeautifulSoup(path.read_bytes(), "html.parser")
    for tag in soup.find_all(STRIP_TAGS):
        tag.decompose()
    main = soup.find("main") or soup.find("article") or soup.body or soup
    return main.get_text(separator="\n")


def pdf_to_text(path: Path) -> str:
    parts: list[str] = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            txt = page.extract_text() or ""
            tables = page.extract_tables()
            for tbl in tables or []:
                for row in tbl:
                    cells = [str(c or "").strip() for c in row]
                    if any(cells):
                        parts.append(" | ".join(cells))
            parts.append(txt)
    return "\n".join(parts)


def main() -> None:
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    sources: list[dict] = []
    for url, slug, category, kind in DATA_SOURCES:
        raw = RAW_DIR / f"{slug}.{'html' if kind == 'html' else 'pdf'}"
        out = CLEAN_DIR / f"{slug}.txt"
        try:
            if kind == "html":
                text = html_to_text(raw)
            else:
                text = pdf_to_text(raw)
            text = clean_text(text)
            out.write_text(text, encoding="utf-8")
            print(f"OK   {slug:22s} {len(text):>8,} chars")
            sources.append({
                "slug": slug,
                "category": category,
                "kind": kind,
                "source_label": f"{slug.replace('-', ' ').title()} ({category})",
                "chars": len(text),
            })
        except Exception as exc:
            print(f"ERR  {slug:22s} {exc.__class__.__name__}: {exc}")

    meta_path = CLEAN_DIR / "_sources.json"
    meta_path.write_text(json.dumps(sources, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nDone -> {CLEAN_DIR}  ({len(sources)} files, meta: _sources.json)")


if __name__ == "__main__":
    main()
