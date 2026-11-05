"""retriever.py — keyword-ranked chunk retrieval from Supabase.

Credentials come from the environment only. There is no hardcoded fallback key
and no mock dataset: if Supabase is unavailable, retrieval returns an empty list
so the guardrail answers "I don't have that information" instead of inventing one.
"""

import os
import re
import time

import httpx
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), "..", "backend", ".env"))

SUPABASE_URL = os.environ.get("SUPABASE_URL", "").rstrip("/")
SUPABASE_SERVICE_KEY = os.environ.get("SUPABASE_SERVICE_KEY", "")

# Fetch a wide candidate window, then rank locally. The database stores
# precomputed embeddings, but no query-embedding worker runs at request time,
# so ranking uses lexical overlap. Limit covers all chunks so KB records
# (high ids) are reachable too.
CANDIDATE_LIMIT = 2000
DEFAULT_MATCH_COUNT = 5

# Abbreviations -> dotted canonical form, so "BCom", "B.Com" and "B COM"
# all normalize to the same token before scoring.
ABBREVIATIONS = {
    "bcom": "b.com",
    "bcm": "b.com",
    "bsc": "b.sc",
    "mcom": "m.com",
    "bba": "b.b.a",
    "mba": "m.b.a",
}

STOPWORDS = {
    "the", "a", "an", "is", "are", "was", "were", "of", "for", "to", "in", "on",
    "and", "or", "do", "does", "did", "how", "what", "when", "where", "which",
    "who", "can", "could", "should", "i", "my", "me", "we", "our", "you", "your",
    "it", "this", "that", "there", "about", "with", "from", "be", "has", "have",
    "will", "would", "please", "tell", "give", "any", "much", "many", "kya",
    "hai", "ka", "ki", "ke", "me", "mein", "ko", "se", "aur", "bhi", "kab",
}


def _headers() -> dict:
    return {
        "apikey": SUPABASE_SERVICE_KEY,
        "Authorization": "Bearer " + SUPABASE_SERVICE_KEY,
        "Content-Type": "application/json",
    }


def _tokens(text: str) -> set[str]:
    """Lowercase word tokens, dropping stopwords and very short fragments.

    Periods are stripped first so abbreviations match their dotted forms
    (e.g. query "BCom" matches content "B.Com"), then known abbreviations are
    expanded to their dotted canonical form (e.g. "BCom" -> "b.com")."""
    words = re.findall(r"[\w\u0900-\u097F]+", (text or "").lower().replace(".", ""))
    tokens = set()
    for word in words:
        if len(word) <= 2 or word in STOPWORDS:
            continue
        tokens.add(ABBREVIATIONS.get(word, word))
    return tokens


def score_chunk(question: str, content: str) -> int:
    """Lexical relevance score: token overlap plus a bonus for exact phrase hits."""
    question_tokens = _tokens(question)
    if not question_tokens:
        return 0
    content_tokens = _tokens(content)
    score = len(question_tokens & content_tokens)
    lowered = (content or "").lower()
    for token in question_tokens:
        if len(token) > 4 and token in lowered:
            score += 1
    return score


# Documents are looked up once and cached for a few minutes: the citation
# metadata (title / link / last_updated) is static and must not add a Supabase
# round-trip to every chat request.
_DOC_CACHE: dict = {"data": None, "fetched_at": 0.0}
_DOC_TTL_SECONDS = 300


def _fetch_documents() -> dict[str, dict]:
    """Map document_id -> citation metadata. Returns {} when unavailable."""
    now = time.time()
    cached = _DOC_CACHE["data"]
    if cached is not None and (now - _DOC_CACHE["fetched_at"]) < _DOC_TTL_SECONDS:
        return cached

    if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
        return {}

    try:
        response = httpx.get(
            SUPABASE_URL + "/rest/v1/documents",
            headers=_headers(),
            params={"select": "id,title,source_link,last_updated"},
            timeout=10,
        )
        if response.status_code != 200:
            return {}
        rows = response.json()
        if not isinstance(rows, list):
            return {}
        mapping = {
            str(row.get("id")): {
                "title": row.get("title") or "",
                "link": row.get("source_link") or None,
                "last_updated": row.get("last_updated") or None,
            }
            for row in rows
            if isinstance(row, dict) and row.get("id") is not None
        }
        _DOC_CACHE["data"] = mapping
        _DOC_CACHE["fetched_at"] = now
        return mapping
    except Exception:
        return {}


_KB_TITLE_RE = re.compile(r"^\[KB:\s*([^\]]+)\]")


def _fallback_title(content: str) -> str:
    """Derive a readable title when the documents table has no row for a chunk."""
    match = _KB_TITLE_RE.match((content or "").strip())
    if match:
        return match.group(1).replace("_", " ").strip()
    return ""


def _attach_citations(chunks: list[dict]) -> list[dict]:
    """Add title / link / last_updated to each chunk so the UI can cite it."""
    if not chunks:
        return chunks
    documents = _fetch_documents()
    for chunk in chunks:
        document = documents.get(str(chunk.get("document_id"))) or {}
        chunk["title"] = document.get("title") or _fallback_title(chunk.get("content", ""))
        chunk["link"] = document.get("link")
        chunk["last_updated"] = document.get("last_updated")
    return chunks


def _fetch_candidates(query_category: str | None) -> list[dict]:
    """Fetch candidate rows from Supabase. Returns [] on any problem.

    Paginates through the chunks table so high-id KB chunks (inserted last)
    are reachable — Supabase caps a single /rest/v1 request at 1000 rows.
    """
    if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
        return []

    page_size = 1000
    offset = 0
    rows: list[dict] = []
    base_params = {"select": "id,content,category,document_id"}
    if query_category:
        base_params["category"] = "eq." + str(query_category)

    try:
        while True:
            params = dict(base_params, limit=str(page_size), offset=str(offset))
            response = httpx.get(
                SUPABASE_URL + "/rest/v1/chunks",
                headers=_headers(),
                params=params,
                timeout=15,
            )
            if response.status_code != 200:
                return []
            batch = response.json()
            if not isinstance(batch, list):
                return []
            if not batch:
                break
            rows.extend(batch)
            if len(batch) < page_size:
                break
            offset += page_size
    except Exception:
        return []

    return [
        {
            "id": row.get("id"),
            "content": row.get("content") or "",
            "category": row.get("category"),
            "document_id": row.get("document_id"),
        }
        for row in rows
        if row.get("content")
    ]


NAV_MARKERS = (
    "home", "about us", "contact us", "vision & mission", "iqac", "placement cell",
    "nirf", "blog", "faculty", "student", "download", "quick links", "more",
    "apply now", "enquire now", "facebook", "instagram", "youtube",
)


def _is_navigation(content: str) -> bool:
    lowered = content.lower()
    lines = [line.strip() for line in content.splitlines() if line.strip()]
    if not lines:
        return False
    avg_length = sum(len(line) for line in lines) / len(lines)
    distinct_markers = sum(1 for marker in NAV_MARKERS if marker in lowered)
    return distinct_markers >= 4 and avg_length < 25


PROCEDURAL_MARKERS = ("step", "click", "register", "process", "procedure", "form", "submit", "login")

def _rank_score(question: str, content: str) -> int:
    score = score_chunk(question, content)
    if _is_navigation(content):
        score -= 10
    lowered = content.lower()
    if any(re.search(r"\b" + re.escape(marker) + r"\b", lowered) for marker in PROCEDURAL_MARKERS):
        score += 2
    return score


CATEGORY_BOOST = 2


def _effective_score(question: str, chunk: dict, category: str | None) -> int:
    """Lexical score plus a boost when the chunk belongs to the detected category."""
    score = _rank_score(question, chunk.get("content") or "")
    if category and (chunk.get("category") or "").strip().lower() == str(category).strip().lower():
        score += CATEGORY_BOOST
    return score

def _similar(left: str, right: str, threshold: float = 0.55) -> bool:
    """Cheap shingle-overlap check used to drop near-duplicate menu blocks."""
    a = left[:600].lower()
    b = right[:600].lower()
    if abs(len(a) - len(b)) > 250:
        return False
    shingles_a = {a[i:i + 4] for i in range(0, max(0, len(a) - 3))}
    shingles_b = {b[i:i + 4] for i in range(0, max(0, len(b) - 3))}
    if not shingles_a or not shingles_b:
        return False
    overlap = len(shingles_a & shingles_b) / min(len(shingles_a), len(shingles_b))
    return overlap >= threshold


def _diverse_top(ranked: list[dict], match_count: int) -> list[dict]:
    """Pick the best chunk from each document first, then fill from the rest.

    Chunks are 500-character windows, so several top-ranked windows often come
    from the same navigation block of the same page. Spreading the selection
    across documents, and skipping near-duplicate menu text, gives the LLM
    broader context instead of three copies of the same sidebar.
    """
    selected: list[dict] = []
    seen_documents: set = set()

    for chunk in ranked:
        document = chunk.get("document_id")
        if document in seen_documents:
            continue
        content = chunk.get("content", "")
        if any(_similar(content, picked.get("content", "")) for picked in selected):
            continue
        selected.append(chunk)
        seen_documents.add(document)
        if len(selected) == match_count:
            return selected

    for chunk in ranked:
        if chunk in selected:
            continue
        selected.append(chunk)
        if len(selected) == match_count:
            break

    return selected


def retrieve(
    question: str = "",
    query_category: str | None = None,
    match_count: int = DEFAULT_MATCH_COUNT,
) -> list[dict]:
    """Return the most relevant chunks for a question.

    Ranking is category filter -> lexical overlap -> stable order. If the
    requested category has no rows, the search falls back to all categories.
    """
    candidates = _fetch_candidates(query_category)
    if not candidates and query_category:
        candidates = _fetch_candidates(None)
    if not candidates:
        return []

    if question.strip():
        ranked = sorted(
            candidates,
            key=lambda chunk: _effective_score(question, chunk, query_category),
            reverse=True,
        )
        relevant = [c for c in ranked if _effective_score(question, c, query_category) > 0]
        # Keep a ranked tail so an unusual phrasing still returns context.
        if not relevant:
            relevant = ranked
        candidates = relevant

    return _attach_citations(_diverse_top(candidates, match_count))


if __name__ == "__main__":
    for q in ["What are the fees for B.Com?", "exam timetable kab aaega?"]:
        results = retrieve(question=q, query_category=None, match_count=2)
        print("Q:", q, "->", len(results), "chunks")
        for item in results:
            print("   -", (item.get("content") or "")[:80], "| category:", item.get("category"))
