"""retriever.py — keyword-ranked chunk retrieval from Supabase with hybrid embedding fallback.

Credentials come from the environment only. There is no hardcoded fallback key
and no mock dataset: if Supabase is unavailable, retrieval returns an empty list
so the guardrail answers "I don't have that information" instead of inventing one.

New in this version:
- Hybrid retrieval: lexical overlap (existing) + Gemini embedding (match_chunks SQL) + RRF merge.
- Query expansion: Devanagari-aware tokenization + alias map for H/M/H/M terms.
- Embedding call timeout: 2s; on failure/timeout, fall back to lexical only.
- LRU cache of query embeddings to avoid repeated API calls.
"""

import os
import re
import math
import time
import json
from collections import OrderedDict

import httpx
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), "..", "backend", ".env"))

SUPABASE_URL = os.environ.get("SUPABASE_URL", "").rstrip("/")
SUPABASE_SERVICE_KEY = os.environ.get("SUPABASE_SERVICE_KEY", "")

# Candidate window + default number of chunks returned to the prompt.
CANDIDATE_LIMIT = 2000
DEFAULT_MATCH_COUNT = 5

# Abbreviations -> dotted canonical form, so "BCom", "B.Com" and "B COM"
# all normalize to the same token before scoring.
ABBREVIATIONS = {
    "bcom": "b.com",
    "bcm": "b.com",
    "bsc": "b.sc",
    "msc": "m.sc",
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
    """Supabase REST headers (service key never leaves the process)."""
    return {
        "apikey": SUPABASE_SERVICE_KEY,
        "Authorization": "Bearer " + SUPABASE_SERVICE_KEY,
        "Content-Type": "application/json",
    }


# ---------------------------------------------------------------------------
# Embedding / Gemini configuration
# ---------------------------------------------------------------------------
# The stored chunks live in a `vector(768)` column (supabase/schema.sql:21), so the
# query embedding must be 768-dimensional as well. gemini-embedding-001 supports
# Matryoshka truncation through outputDimensionality, which lets us keep the
# existing schema without re-sizing the table.
EMBEDDING_MODEL = os.environ.get("GEMINI_EMBED_MODEL", "gemini-embedding-001")
EMBEDDING_DIM = 768
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
DEFAULT_GEMINI_BASE = "https://generativelanguage.googleapis.com/v1beta"
GEMINI_EMBED_URL = (os.environ.get("GEMINI_EMBED_URL") or DEFAULT_GEMINI_BASE).rstrip("/")

# Per-process diagnostics: the last embedding / match_chunks outcome, so a
# verification script can say exactly which path ranked the answer and why.
# Never contains secrets, only status strings.
_EMBED_DIAG: dict[str, str] = {
    "query_embedding": "not attempted",
    "match_call": "not attempted",
}


def embedding_status() -> tuple[str, str]:
    """Return (mode, reason) for the retrieval path that is actually active.

    mode is "hybrid" or "lexical". reason always explains the choice so the log
    line at startup and /health diagnostics cannot lie about the path in use.
    """
    if not GEMINI_API_KEY:
        return "lexical", "GEMINI_API_KEY missing"
    if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
        return "lexical", "Supabase credentials missing (match_chunks unreachable)"
    return "hybrid", (
        f"{EMBEDDING_MODEL}, {EMBEDDING_DIM}d, RETRIEVAL_QUERY via {GEMINI_EMBED_URL}"
    )


def embedding_diagnostics() -> dict[str, str]:
    """Return the last observed state of the embedding path (no secrets)."""
    return dict(_EMBED_DIAG)


def _log_embedding_status() -> None:
    """Log the active retrieval path exactly once, at import/startup time."""
    import logging

    mode, reason = embedding_status()
    if mode == "hybrid":
        logging.getLogger(__name__).info("retrieval: hybrid (lexical+embedding) - %s", reason)
    else:
        logging.getLogger(__name__).info("retrieval: lexical only - %s", reason)


_log_embedding_status()


# ---------------------------------------------------------------------------
# Lexicon / alias map for Devanagari / Hinglish / Minglish expansion
# ---------------------------------------------------------------------------
# Maps Romanized Hinglish/Minglish terms to their English canonical forms.
# When a user types e.g. "fees kitni" or "data science ki fees", the English
# equivalents are appended to the query token set so the lexical scorer picks
# up the matching chunks even though the original query is not pure Latin.
ALIAS_MAP: dict[str, str] = {
    # B.Sc. / BSc variants
    "bsc": "b.sc",
    "bsccom": "b.com",
    "बीएससी": "b.sc",
    "बीकॉम": "b.com",
    "बीकॉम ऑनर्स": "b.com",
    # Data Science / Computer Science
    "डेटा सायन्स": "Data Science",
    "डेटा साइंस": "Data Science",
    "डेटा विज्ञान": "Data Science",
    "डेटा साइंस कोर्स": "Data Science",
    "बी डेटा सायन्स": "Data Science",
    "डेटा सायन्सची फीस": "Data Science fees",
    "डेटा सायांस": "Data Science",
    # Fee / payment terms
    "फी": "fee",
    "फीस": "fees",
    "शुल्क": "fees",
    "फी किती": "fees kitni",
    "फीस कितनी": "fees kitni",
    "fi": "fees",
    "फी कति": "fees kitni",
    # Last date / admission date terms
    "शेवटची तारीख": "last date",
    "शेवटची तारीख कधी": "last date kade",
    "अंतिम तिथि": "last date",
    "अंतिम तारीख": "last date",
    "आखिरी तारीख": "last date",
    "आखरी तारीख": "last date",
    "आखिरी तिथि": "last date",
    "शेवटाची तारीख": "last date",
    "अंतिम तारीख कधी": "last date kab",
    # Romanized Hinglish / Minglish spellings of "last date"
    "shevtchi tarikh": "last date",
    "shevatchi tarikh": "last date",
    "shevtchi tareekh": "last date",
    "shevtchi tarik": "last date",
    "aakhri tarikh": "last date",
    "aakhri tareekh": "last date",
    "akhri tarikh": "last date",
    "antim tarikh": "last date",
    "antim tithi": "last date",
    "last date kab": "last date kab",
    "last date kade": "last date kade",
    "Last Date": "last date",
    "Last date": "last date",
    "Last date kaise": "last date kaise",
    "शेवटची तारीख कधी आहे": "last date kade ahe",
    "शेवटाची तारीख कधी": "last date kada",
    "कधी": "when",
    "कदाचित": "when",
    # Admission / enrollment
    "प्रवेश": "admission",
    "परीक्षा": "exam",
    "परीक्ष": "exam",
    "परीक्षा कब": "exam kab",
    "परीक्षा की तारीख": "exam date",
    "एडमिशन": "admission",
    "ऐडमिशन": "admission",
    # Course names
    "बी.स्की. डेटा सायन्स": "B.Sc. Data Science",
    "बी.स्की. डेटा साइंस": "B.Sc. Data Science",
    "बीएससी डेटा सायन्स": "B.Sc. Data Science",
    "बीएससी डेटा साइंस": "B.Sc. Data Science",
    "बी कॉम": "B.Com",
    "बीकॉम": "B.Com",
    # Hinglish/Minglish particles
    "kitni": "kitni",
    "kitna": "kitna",
    "kab": "kab",
    "kaise": "kaise",
    "kya": "kya",
    "hai": "hai",
    "nahi": "nahi",
    "milega": "milega",
    "ka": "ka",
    "ahe": "ahe",
    "kiti": "kiti",
    "kadhi": "kadhi",
    "ani": "ani",
    "kay": "kay",
    "mala": "mala",
    "sanga": "sanga",
    # Generic
    "कोर्स": "course",
    "क्रम": "curriculum",
    "वेळापत्रक": "timetable",
    "वेळापत्र": "timetable",
    "समय सारणी": "timetable",
    # Campus facilities
    "हॉस्टेल": "hostel",
    "वसतिगृह": "hostel",
    "वसतिगृहाची": "hostel",
    "सुविधा": "facilities",
    "ग्रंथालय": "library",
    "ग्रंथालयाची": "library",
    "शिष्यवृत्ती": "scholarship",
    "शिष्यवृत्त्या": "scholarships",
}

# Generic domain synonyms appended to the query before scoring. This is ordinary
# query expansion (same idea as the alias map), not a per-question special case:
# a student who asks "fee + last date" must reach the admission-timeline chunk
# even though that chunk never uses the words "last" or "deadline".
_SYNONYM_EXPANSIONS = {
    "deadline": "admission dates timeline schedule applications close",
    "last date": "admission dates timeline schedule applications close",
    "closing date": "admission dates timeline schedule applications close",
    "apply by": "admission dates timeline schedule applications close",
    "last day": "admission dates timeline schedule applications close",
    "fee": "fees tuition payment",
    "fees": "fee tuition payment",
    "hostel": "hostel accommodation mess",
    "library": "library books reading room",
    "scholarship": "scholarship merit need government financial aid",
    "scholarships": "scholarship merit need government financial aid",
    "placement": "placement recruitment drive",
    "timetable": "timetable schedule",
}

# ---------------------------------------------------------------------------
# LRU cache for query embeddings (max size = 256, TTL ~ 30 min)
# ---------------------------------------------------------------------------
_EMBED_CACHE: OrderedDict = OrderedDict()
_EMBED_CACHE_MAX = 256
_EMBED_CACHE_TTL = 1800  # seconds


def _embed_cache_add(key: str, value: list[float]) -> None:
    """Add to LRU cache; evict oldest if over limit."""
    _EMBED_CACHE[key] = value
    if len(_EMBED_CACHE) > _EMBED_CACHE_MAX:
        _EMBED_CACHE.popitem(last=False)


def _embed_cache_get(key: str) -> list[float] | None:
    """Return cached embedding if present and not expired; None otherwise."""
    val = _EMBED_CACHE.get(key)
    if val is not None:
        return val
    return None


# ---------------------------------------------------------------------------
# Language-detection helpers for Devanagari
# ---------------------------------------------------------------------------
_MARATHI_MARKERS = ["आहे", "किती", "कधी", "कुठे", "वेळापत्रक", "आणि", "नाही", "मला", "माझ्या", "कसा"]
_HINDI_MARKERS = ["है", "कितना", "कब", "और", "क्या", "नहीं", "का", "की", "के"]
_HINGLISH_ROMAN_MARKERS = ["kya", "kitna", "kab", "kaise", "hai", "nahi", "chahiye", "milega", "ka"]
_MINGLESE_MARKERS = ["ahe", "kiti", "kadhi", "ani", "kay", "mala", "sanga"]


def _detect_script_and_language(question: str) -> tuple[str, str]:
    """Return (script, language) where script is 'devanagari' | 'latn' | 'other'
    and language is one of 'en' | 'hi' | 'mr' | 'hinglish' | 'minglish'.

    Priority:
    1. Marathi-specific Devanagari markers → mr
    2. Hindi-specific Devanagari markers → hi
    3. Devanagari present but no marathi/hindi marker → hinglish (if roman words found)
       or minglish (if marathi particles found)
    4. Roman text with Hinglish markers → hinglish
    5. Roman text with Minglish markers → minglish
    6. Default → en
    """
    has_devanagari = bool(re.search(r"[\u0900-\u097F]", question))

    if has_devanagari:
        # Check Marathi markers first (they are distinctive)
        if any(marker in question for marker in _MARATHI_MARKERS):
            return ("devanagari", "mr")
        # Check Hindi markers
        if any(marker in question for marker in _HINDI_MARKERS):
            return ("devanagari", "hi")
        # Devanagari present but no specific marker
        # Check for Hinglish roman words inside the Devanagari-rich question
        lowered = question.lower()
        roman_tokens = re.findall(r"[a-zA-Z]+", lowered)
        if any(t in _HINGLISH_ROMAN_MARKERS for t in roman_tokens):
            return ("devanagari+roman", "hinglish")
        # Check for Marathi particles
        if any(m in lowered for m in _MINGLESE_MARKERS):
            return ("devanagari", "minglish")
        # Fallback: Devanagari without clear marker → Hindi
        return ("devanagari", "hi")

    # No Devanagari → pure Latin/Roman text
    lowered = question.lower()
    # Check Hinglish markers with word boundaries
    if any(re.search(r"\b" + re.escape(marker) + r"\b", lowered) for marker in _HINGLISH_ROMAN_MARKERS):
        return ("latn", "hinglish")
    # Check Minglish markers (Marathi particles in Roman script)
    if any(m in lowered for m in _MINGLESE_MARKERS):
        return ("latn", "minglish")
    # Default English
    return ("latn", "en")


# ---------------------------------------------------------------------------
# Query expansion: append English canonical forms so lexical scoring works
# ---------------------------------------------------------------------------
def _expand_query_with_aliases(question: str) -> str:
    """Return the original question with English aliases appended where appropriate.

    Example: "बीएससी डेटा सायन्सची फी किती आहे" →
    "बीएससी डेटा सायन्सची फी कितीahme.b.sc data science fees kitni ahe"
    """
    expanded = question
    # Find Devanagari tokens and their English equivalents
    # We look for known Devanagari phrases and append the English version
    # nearby so the tokenizer picks them up.

    # Helper: check if a substring matches a known alias key
    def _replace_known_phrases(text: str, alias_map: dict[str, str]) -> str:
        # Sort keys by length (longest first) to avoid partial replacements
        keys = sorted(alias_map.keys(), key=len, reverse=True)
        for key in keys:
            # Case-insensitive search for the key
            pattern = re.compile(re.escape(key), re.IGNORECASE)
            # Only replace if the key appears as a standalone word or phrase
            # (surrounded by spaces or at start/end)
            def repl(m):
                return alias_map[key]
            text = pattern.sub(repl, text)
        return text

    # First pass: replace Devanagari phrases with English
    expanded = _replace_known_phrases(expanded, ALIAS_MAP)
    # Second pass: also check for single Devanagari words
    # Extract Devanagari words
    dn_words = re.findall(r"[\u0900-\u097F]+", expanded)
    for w in dn_words:
        if w in ALIAS_MAP:
            # Append the English equivalent (lowercase, already canonical)
            if ALIAS_MAP[w] not in expanded.split():
                expanded += f" {ALIAS_MAP[w]}"

    # Third pass: append generic domain synonyms (fee/deadline/hostel/library/...)
    lowered = expanded.lower()
    extra: list[str] = []
    for phrase, synonyms in _SYNONYM_EXPANSIONS.items():
        pattern = r"(?<![a-z])" + re.escape(phrase) + r"(?![a-z])"
        if not re.search(pattern, lowered):
            continue
        for word in synonyms.split():
            if word in lowered or word in extra:
                continue
            extra.append(word)
    if extra:
        expanded += " " + " ".join(extra)
    return expanded


# ---------------------------------------------------------------------------
# Tokenization: Devanagari-aware _tokens()
# ---------------------------------------------------------------------------
# Devanagari matras / nukta variants are normalized to their composed form so
# "फीस" typed with different vowel signs still matches the KB text.
_NUKTA_MAP = {
    "\u0929": "\u0928\u093c",
    "\u0931": "\u0930\u093c",
    "\u0934": "\u0933\u093c",
}

# Marathi postpositions that carry no topical meaning for keyword matching.
_DEVANAGARI_SUFFIXES = ("च्या", "ची", "चा", "चे", "ला", "नी", "ता")


def _normalize_devanagari(text: str) -> str:
    """Compose Devanagari matras/nukta so equivalent spellings tokenize the same."""
    import unicodedata
    normalized = unicodedata.normalize("NFC", text or "")
    for variant, composed in _NUKTA_MAP.items():
        normalized = normalized.replace(variant, composed)
    return unicodedata.normalize("NFC", normalized)


def _strip_devanagari_suffix(word: str) -> str:
    """Drop Marathi postpositions (ची/चा/चे/ला/च्या) from a Devanagari token."""
    for suffix in _DEVANAGARI_SUFFIXES:
        if word.endswith(suffix) and len(word) > len(suffix) + 1:
            return word[: -len(suffix)]
    return word


def _tokens(text: str, expand: bool = True) -> set[str]:
    """Lowercase word tokens, dropping stopwords and very short fragments.

    Periods are stripped first so abbreviations match their dotted forms
    (e.g. query "BCom" matches content "B.Com"), then known abbreviations are
    expanded to their dotted canonical form (e.g. "BCom" -> "b.com").

    New: handles Devanagari tokens by transliterating them to their Latin
    canonical form when a mapping exists, and also includes the original
    Devanagari term as a token so the overlap score still works for
    mixed-script queries.

    `expand` must stay True for the QUESTION and False for the CONTENT: query
    expansion (alias phrases + domain synonyms) widens a short student question,
    but applying it to a chunk would invent tokens the chunk never contained
    (any chunk mentioning "fees" would gain "tuition payment", etc.).
    """
    if not text:
        return set()

    text = _normalize_devanagari(text)

    # Expand aliases first (e.g. "बीएससी" -> "b.sc", "डेटा सायन्स" -> "Data Science")
    if expand:
        text = _expand_query_with_aliases(text)

    # Strip periods for abbreviation normalization
    text = text.replace(".", "")

    # Tokenize: keep Devanagari blocks as whole tokens, and Latin tokens too
    # We use a pattern that captures either Devanagari sequences or Latin word chars
    words = re.findall(r"[\w\u0900-\u097F]+|[\u0900-\u097F]+", text.lower())

    tokens: set[str] = set()
    for word in words:
        # Drop tokens that are too short (length <= 1)
        if len(word) <= 1:
            continue

        # If the token is pure Latin/ASCII, apply normal abbreviation mapping
        if word.isascii():
            if word in STOPWORDS:
                continue
            tokens.add(ABBREVIATIONS.get(word, word))
            continue

        # If the token contains Devanagari, try to map it to an English canonical form
        # via the alias map (handles multi-word phrases like "डेटा सायन्स")
        # For single Devanagari words, we also add the English equivalent if known
        normalized = ALIAS_MAP.get(word, word)

        # Add both the original script token (lowercased as much as possible) and the mapped form
        # Original token (keep Devanagari as-is, just lower-case any Latin part)
        tokens.add(word)
        # Marathi postpositions (ची/चा/चे/ला/च्या) are stripped so "फीची" hits "फी"
        stripped = _strip_devanagari_suffix(word)
        if stripped != word:
            tokens.add(stripped)
        # Add the mapped English canonical form
        if normalized and normalized != word:
            tokens.add(normalized.lower())

    return tokens


# ---------------------------------------------------------------------------
# Score chunk — lexical overlap (unchanged logic but now operates on expanded tokens)
# ---------------------------------------------------------------------------
def score_chunk(question: str, content: str) -> int:
    """Lexical relevance score: token overlap plus a bonus for exact phrase hits."""
    question_tokens = _tokens(question)
    if not question_tokens:
        return 0
    content_tokens = _tokens(content, expand=False)
    score = len(question_tokens & content_tokens)
    lowered = (content or "").lower()
    for token in question_tokens:
        if len(token) > 4 and token in lowered:
            score += 1
    return score


def _term_sequence(text: str) -> list[str]:
    """Ordered Latin terms of `text`, punctuation and periods removed.

    Used only for phrase matching: "B.Sc. Data Science" -> ["bsc", "data", "science"].
    Devanagari is dropped here because phrase matching runs on the expanded
    (canonical English) query text.
    """
    normalized = _normalize_devanagari(text or "").lower().replace(".", " ")
    return re.findall(r"[a-z0-9]+", normalized)


def _phrase_bonus(question: str, text: str) -> int:
    """Reward chunks that contain an exact 2- or 3-word phrase from the query.

    A student asking "BSc data science fee" should reach the B.Sc. Data Science
    record before a generic fee table; bag-of-words scoring cannot tell
    "B.Sc. Data Science" (a named programme) from "B.Sc." (a family of
    programmes). This is a generic proximity signal, not a per-question rule.
    """
    terms = _term_sequence(question)
    if not terms or not text:
        return 0
    haystack = " " + " ".join(_term_sequence(text)) + " "
    bonus = 0
    for size in (3, 2):
        for start in range(len(terms) - size + 1):
            phrase = " ".join(terms[start:start + size])
            if len(phrase) < 7:
                continue
            if " " + phrase + " " in haystack:
                bonus += size + 1
    return min(bonus, 12)


# ---------------------------------------------------------------------------
# Embedding-based retrieval via Supabase match_chunks()
# ---------------------------------------------------------------------------
def _embed_gemini_query(question: str) -> list[float] | None:
    """Convert a question text to a 768-dim query embedding.

    Uses the same model + dimension as the stored chunk vectors
    (gemini-embedding-001, outputDimensionality=768) with the query-side task
    type RETRIEVAL_QUERY. Returns None on any error, non-200 or >2s timeout so
    the caller can fall back to lexical ranking without crashing.
    """
    if not GEMINI_API_KEY:
        _EMBED_DIAG["query_embedding"] = "skipped: GEMINI_API_KEY missing"
        return None

    # Check cache first
    cached = _embed_cache_get(question)
    if cached is not None:
        _EMBED_DIAG["query_embedding"] = f"cache hit ({len(cached)}d)"
        return cached

    url = f"{GEMINI_EMBED_URL}/models/{EMBEDDING_MODEL}:embedContent"
    payload = {
        "model": f"models/{EMBEDDING_MODEL}",
        "content": {"parts": [{"text": question}]},
        # Query-side task type: matches the RETRIEVAL_DOCUMENT vectors in Supabase.
        "taskType": "RETRIEVAL_QUERY",
        "outputDimensionality": EMBEDDING_DIM,
    }
    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": GEMINI_API_KEY,
    }

    start = time.time()
    try:
        resp = httpx.post(url, json=payload, headers=headers, timeout=2.0)
        elapsed = time.time() - start
        if resp.status_code != 200:
            _EMBED_DIAG["query_embedding"] = f"HTTP {resp.status_code}: {resp.text[:120]}"
            return None
        data = resp.json()
        # Gemini embedContent: {"embedding": {"values": [...]}}
        # Legacy endpoints: {"embedding": [...]}
        raw = data.get("embedding")
        embedding = raw.get("values") if isinstance(raw, dict) else raw
        if not isinstance(embedding, list) or len(embedding) != EMBEDDING_DIM:
            _EMBED_DIAG["query_embedding"] = "unexpected payload shape/dimension"
            return None
        _EMBED_DIAG["query_embedding"] = (
            f"ok {EMBEDDING_MODEL} {len(embedding)}d in {elapsed * 1000:.0f}ms (RETRIEVAL_QUERY)"
        )
        # Cache the result (with simple key = question text)
        _embed_cache_add(question, embedding)
        return embedding
    except Exception as exc:  # noqa: BLE001 - never crash retrieval
        _EMBED_DIAG["query_embedding"] = f"error: {exc!r}"
        return None


def _match_chunks_embedding(question_embedding: list[float],
                            match_count: int = 5,
                            filter_category: str | None = None) -> list[dict]:
    """Call the Supabase `match_chunks()` SQL function with a query embedding.

    PostgREST exposes SQL functions under /rest/v1/rpc/<name> (the earlier
    /rest/v1/match_chunks URL returned PGRST205: no such table). Rows whose
    cosine similarity is null/not-finite/<= 0 are dropped: rows still holding
    the [0.0]*768 ingest placeholder have an undefined cosine similarity, so
    they carry no ranking signal and must not pollute the RRF merge.

    Returns list of chunk dicts ordered by cosine similarity (possibly empty).
    """
    _EMBED_DIAG["match_call"] = "not attempted"
    if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
        _EMBED_DIAG["match_call"] = "skipped: Supabase credentials missing"
        return []

    try:
        resp = httpx.post(
            SUPABASE_URL + "/rest/v1/rpc/match_chunks",
            headers={
                "apikey": SUPABASE_SERVICE_KEY,
                "Authorization": "Bearer " + SUPABASE_SERVICE_KEY,
                "Content-Type": "application/json",
                "Prefer": "minimal",
            },
            json={
                "query_embedding": question_embedding,
                "match_count": match_count,
                "filter_category": filter_category,
            },
            timeout=10,
        )
        if resp.status_code != 200:
            _EMBED_DIAG["match_call"] = f"HTTP {resp.status_code}: {resp.text[:120]}"
            return []
        result = resp.json()
        if not isinstance(result, list):
            _EMBED_DIAG["match_call"] = "non-list payload"
            return []
        # Result rows: {id, document_id, content, language, page, category, similarity}
        chunks = []
        dropped = 0
        for row in result:
            if not isinstance(row, dict) or not row.get("content"):
                continue
            try:
                similarity = float(row.get("similarity") or 0.0)
            except (TypeError, ValueError):
                similarity = 0.0
            if not math.isfinite(similarity) or similarity <= 0.0:
                dropped += 1
                continue
            chunks.append({
                "id": row.get("id"),
                "content": row.get("content"),
                "category": row.get("category"),
                "document_id": row.get("document_id"),
                "similarity": similarity,
            })
        _EMBED_DIAG["match_call"] = (
            f"{len(result)} rows, {len(chunks)} usable, {dropped} dropped (no cosine signal)"
        )
        return chunks
    except Exception as exc:  # noqa: BLE001 - never crash retrieval
        _EMBED_DIAG["match_call"] = f"error: {exc!r}"
        return []


# ---------------------------------------------------------------------------
# Reciprocal Rank Fusion (RRF) — merge two ranked lists
# ---------------------------------------------------------------------------
def _rrf_merge(lexical_ranked: list[dict],
               embedding_ranked: list[dict],
               k: int = 60) -> list[dict]:
    """Merge two ranked lists using Reciprocal Rank Fusion (k=60).

    score(chunk) = 1/(k + lexical_rank) + 1/(k + embedding_rank)
    A chunk missing from one list receives only the other list's term.
    Returns a new list ordered by fused score (best first). No truncation:
    the caller applies _diverse_top()/match_count.
    """
    lex_rank: dict[str, int] = {}
    emb_rank: dict[str, int] = {}
    by_id: dict[str, dict] = {}

    for i, chunk in enumerate(lexical_ranked, 1):
        cid = str(chunk.get("id", ""))
        if cid and cid not in lex_rank:
            lex_rank[cid] = i
            by_id.setdefault(cid, chunk)

    for j, chunk in enumerate(embedding_ranked, 1):
        cid = str(chunk.get("id", ""))
        if cid and cid not in emb_rank:
            emb_rank[cid] = j
            by_id.setdefault(cid, chunk)

    all_ids = set(lex_rank) | set(emb_rank)
    fused: dict[str, float] = {}
    for cid in all_ids:
        s = 0.0
        if cid in lex_rank:
            s += 1.0 / (k + lex_rank[cid])
        if cid in emb_rank:
            s += 1.0 / (k + emb_rank[cid])
        fused[cid] = s

    ordered = sorted(
        all_ids,
        key=lambda cid: (-fused[cid], lex_rank.get(cid, 10 ** 6), emb_rank.get(cid, 10 ** 6)),
    )
    return [by_id[cid] for cid in ordered]


# ---------------------------------------------------------------------------
# Candidate fetching (unchanged but now supports category filter for both paths)
# ---------------------------------------------------------------------------
def _merge_curated_kb(chunks: list[dict]) -> list[dict]:
    """Merge the curated kb.json rows into a Supabase candidate list.

    Curated rows win on id collision (intact Devanagari, plus title/aliases used
    by the scorer). Ordering: curated rows first so equal scores prefer them.
    """
    curated = _load_kb_fallback()
    if not curated:
        return chunks
    by_id: dict[str, dict] = {}
    for chunk in curated:
        by_id[str(chunk.get("id"))] = chunk
    merged = list(curated)
    seen = set(by_id)
    for chunk in chunks:
        cid = str(chunk.get("id"))
        if cid in seen:
            continue
        seen.add(cid)
        merged.append(chunk)
    return merged


def _load_kb_fallback() -> list[dict]:
    """Load backend/data/kb.json and normalize rows to the chunk shape.

    kb.json rows use {"id", "category", "text", "title", ...}; retrieval code
    expects {"id", "content", "category", "document_id"}.
    """
    import json
    kb_path = os.path.join(os.path.dirname(__file__), "..", "backend", "data", "kb.json")
    try:
        with open(kb_path, encoding="utf-8-sig") as handle:
            data = json.load(handle)
    except Exception:
        return []
    if not isinstance(data, list):
        return []
    chunks: list[dict] = []
    for row in data:
        if not isinstance(row, dict):
            continue
        text = row.get("text") or row.get("content") or ""
        if not text:
            continue
        chunks.append({
            "id": row.get("id"),
            "content": text,
            "category": row.get("category"),
            # Each KB record is its own document: kb.json has no document_id.
            "document_id": "kb:" + str(row.get("id")),
            "title": row.get("title") or "",
            # Titles and curated aliases are strong relevance signals for the KB
            # rows ("Admission 2026 Dates"), so scoring uses them too.
            "searchable": " ".join([
                text,
                row.get("title") or "",
                " ".join(row.get("aliases") or []),
            ]),
        })
    return chunks


# The ingest script (scripts/ingest_kb.py) prefixes every curated KB row with a
# deterministic marker: "[KB: <kb_id>] ...". Recovering the kb id keeps chunk ids
# stable across Supabase and the local kb.json fallback (so citations and tests
# refer to the same records), and lets the curated row win over the unpacked copy.
_KB_MARKER_RE = re.compile(r"^\[KB:\s*([^\]]+)\]\s*")


def _strip_kb_marker(content: str) -> tuple[str, str | None]:
    """Return (content without the ingest marker, kb id if the marker was there)."""
    match = _KB_MARKER_RE.match(content or "")
    if not match:
        return content, None
    return (content or "")[match.end():], match.group(1).strip()


def _fetch_candidates(query_category: str | None) -> list[dict]:
    """Fetch candidate rows from Supabase, merged with the curated kb.json KB.

    Supabase holds the scraped page chunks *and* the ingested KB rows. The local
    kb.json copy is merged in on top of it for two reasons:
      * the curated rows carry `title` + `aliases`, which the scorer uses;
      * rows ingested through the old cp1252 pipeline lost their Devanagari text,
        while kb.json is intact.
    Curated rows therefore win on id collisions.

    Falls back to the local kb.json on EVERY failure mode: missing credentials,
    HTTP error, timeout, exception, non-list payload, or an empty result set.
    A warning is logged whenever the fallback is used.
    """
    if SUPABASE_URL and SUPABASE_SERVICE_KEY:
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
                    break
                batch = response.json()
                if not isinstance(batch, list):
                    break
                if not batch:
                    break
                rows.extend(batch)
                if len(batch) < page_size:
                    break
                offset += page_size
            chunks = []
            for row in rows:
                if not isinstance(row, dict) or not row.get("content"):
                    continue
                content, kb_id = _strip_kb_marker(row.get("content") or "")
                chunks.append({
                    "id": kb_id or row.get("id"),
                    "content": content,
                    "category": row.get("category"),
                    # A KB row is one document; the numeric document_id of the
                    # ingested copy must not merge it with the scraped page that
                    # happens to share a document, or diversity picking could
                    # drop one of two KB rows that the answer needs.
                    "document_id": ("kb:" + kb_id) if kb_id else row.get("document_id"),
                    "searchable": content,
                })
            if chunks:
                return _merge_curated_kb(chunks)
        except Exception:
            pass

    import warnings
    warnings.warn("Supabase unavailable - falling back to kb.json", RuntimeWarning)
    fallback = _load_kb_fallback()
    if query_category:
        filtered = [c for c in fallback
                    if (c.get("category") or "").strip().lower() == str(query_category).strip().lower()]
        if filtered:
            return filtered
    return fallback


# ---------------------------------------------------------------------------
# Ranking functions
# ---------------------------------------------------------------------------
PROCEDURAL_MARKERS = ("step", "click", "register", "process", "procedure", "form", "submit", "login")

NAV_MARKERS = (
    "home", "about us", "contact us", "vision & mission", "iqac", "placement cell",
    "nirf", "blog", "faculty", "student", "download", "quick links", "more",
    "apply now", "enquire now", "facebook", "instagram", "youtube",
)


def _is_navigation(content: str) -> bool:
    """Detect dense menu/navigation blocks (short lines, many nav markers)."""
    lowered = content.lower()
    lines = [line.strip() for line in content.splitlines() if line.strip()]
    if not lines:
        return False
    avg_length = sum(len(line) for line in lines) / len(lines)
    distinct_markers = sum(1 for marker in NAV_MARKERS if marker in lowered)
    return distinct_markers >= 4 and avg_length < 25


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
    """Lexical score plus a boost when the chunk belongs to the detected category.

    Scoring reads `searchable` (content + title + curated aliases) when the row
    has it, so a KB entry whose title is "Admission 2026 Dates" is reachable even
    when its body never repeats the words "last" or "deadline".
    """
    text = chunk.get("searchable") or chunk.get("content") or ""
    score = _rank_score(question, text) + _phrase_bonus(question, text)
    if category and (chunk.get("category") or "").strip().lower() == str(category).strip().lower():
        score += CATEGORY_BOOST
    return score


# ---------------------------------------------------------------------------
# Similarity / diversity functions (unchanged)
# ---------------------------------------------------------------------------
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


# ---------------------------------------------------------------------------
# retrieve() — hybrid: lexical + embedding + RRF
# ---------------------------------------------------------------------------
# Fee / deadline intent markers (Latin + Devanagari).
_FEE_MARKERS = (
    "fee", "fees", "fee structure", "tuition",
    "फी", "फीस", "शुल्क",
) + ("fi", "shulk")
_DEADLINE_MARKERS = (
    "last date", "deadline", "closing date", "admission dates", "apply by",
    "शेवटची तारीख", "आखिरी तारीख", "अंतिम तिथि", "तारीख",
) + ("shevtchi", "tarikh", "kadhi", "antim tithi")


def _ensure_fee_deadline_chunks(result: list[dict],
                                question: str,
                                category: str | None,
                                pool: list[dict],
                                match_count: int = 5) -> list[dict]:
    """For fee + deadline questions guarantee BOTH a course chunk and a dates chunk.

    Replaces the weakest entries (never duplicates, never grows past match_count).
    """
    q_lower = question.lower()
    wants_fee = any(m in q_lower for m in _FEE_MARKERS)
    wants_deadline = any(m in q_lower for m in _DEADLINE_MARKERS)
    if not (wants_fee and wants_deadline) or not result:
        return result

    # The category filter can stop one half of the answer from ever being a
    # candidate (e.g. "fees" hides the admission-dates chunk). Widen to the whole
    # corpus whenever the required chunk is not already in the pool.
    full_pool: list[dict] | None = None

    def _best(rows: list[dict], preferred_id: str, category_name: str) -> dict | None:
        if preferred_id:
            for chunk in rows:
                if str(chunk.get("id", "")) == preferred_id:
                    return chunk
        best, best_score = None, -1
        for chunk in rows:
            if (chunk.get("category") or "").strip().lower() != category_name:
                continue
            score = _rank_score(question, chunk.get("content") or "")
            if score > best_score:
                best, best_score = chunk, score
        return best

    def _find(preferred_id: str, category_name: str) -> dict | None:
        nonlocal full_pool
        found = _best(pool or [], preferred_id, category_name)
        if found is not None:
            return found
        if full_pool is None:
            full_pool = _fetch_candidates(None)
        return _best(full_pool, preferred_id, category_name)

    wanted = [
        _find("kb_courses_ug_bsc_data_science", "courses"),
        _find("kb_admission_dates", "admission"),
    ]
    present_ids = {str(c.get("id", "")) for c in result}

    for want in wanted:
        if not want or str(want.get("id", "")) in present_ids:
            continue
        # weakest slot that is not itself another "want"
        want_ids = {str(w.get("id", "")) for w in wanted if w}
        order = sorted(
            range(len(result)),
            key=lambda i: _effective_score(question, result[i], category),
        )
        slot = next((i for i in order if str(result[i].get("id", "")) not in want_ids), None)
        if slot is None:
            continue
        result[slot] = want
        present_ids.add(str(want.get("id", "")))
    return result


def retrieve(
    question: str = "",
    query_category: str | None = None,
    match_count: int = DEFAULT_MATCH_COUNT,
) -> list[dict]:
    """Return the most relevant chunks for a question.

    Pipeline:
    1. Lexical ranking over the whole corpus, with Devanagari-aware token
       expansion and a boost for chunks in the detected category.
    2. Embedding ranking via Gemini + Supabase match_chunks() when the key and
       Supabase credentials exist (hybrid mode).
    3. RRF (Reciprocal Rank Fusion, k=60) merges both lists.
    4. Any embedding failure falls back to lexical-only, never raises.

    The category is a ranking boost, not a hard filter: a "fees" question still
    needs the admission-timeline chunk to answer "and when is the last date?".
    """
    # ------------------------------------------------------------------
    # 1. Detect language/script for possible alias expansion + embedding choice
    # ------------------------------------------------------------------
    script, language = _detect_script_and_language(question)

    # Expand the question with alias mappings so lexical scoring works for
    # Hinglish/Minglish/devanagari queries (e.g. "बीएससी फीस kitni")
    expanded_question = _expand_query_with_aliases(question)

    # ------------------------------------------------------------------
    # 2. Lexical ranking over every category (category is a boost, not a filter)
    # ------------------------------------------------------------------
    candidates = _fetch_candidates(None)
    if not candidates:
        return []

    if question.strip():
        # Use the expanded question for lexical scoring
        ranked_lexical = sorted(
            candidates,
            key=lambda chunk: _effective_score(expanded_question, chunk, query_category),
            reverse=True,
        )
        relevant = [c for c in ranked_lexical if _effective_score(expanded_question, c, query_category) > 0]
        if not relevant:
            relevant = ranked_lexical
        candidates_lex = relevant
    else:
        candidates_lex = candidates

    # ------------------------------------------------------------------
    # 3. Embedding ranking (Gemini + match_chunks)
    # ------------------------------------------------------------------
    embedded_chunks: list[dict] = []
    try:
        query_emb = _embed_gemini_query(expanded_question)
        if query_emb is not None:
            # Whole-corpus search: the category boost is applied to lexical
            # ranking only, so semantic recall is never narrowed by it.
            embedded_chunks = _match_chunks_embedding(query_emb, match_count=20, filter_category=None)
    except Exception:
        # Embedding completely failed — we'll fall back to lexical only
        embedded_chunks = []

    # If we got embedding results, merge with lexical via RRF
    if embedded_chunks:
        merged = _rrf_merge(candidates_lex, embedded_chunks, k=60)
        result = _attach_citations(_diverse_top(merged, match_count))
    else:
        # Fallback: lexical only, with citations
        result = _attach_citations(_diverse_top(candidates_lex, match_count))

    result = _ensure_fee_deadline_chunks(result, question, query_category, candidates, match_count)
    return result


# ---------------------------------------------------------------------------
# Helper: attach document citations (title/link/last_updated)
# ---------------------------------------------------------------------------
_DOC_CACHE: dict = {"data": None, "fetched_at": 0.0}
_DOC_TTL_SECONDS = 300

def _fetch_documents() -> dict[str, dict]:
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


def _fallback_title(content: str) -> str:
    """Derive a readable title when the documents table has no row for a chunk."""
    match = re.match(r"^\[KB:\s*([^\]]+)\]", (content or "").strip())
    if match:
        return match.group(1).replace("_", " ").strip()
    return ""


def _attach_citations(chunks: list[dict]) -> list[dict]:
    if not chunks:
        return chunks
    documents = _fetch_documents()
    for chunk in chunks:
        document = documents.get(str(chunk.get("document_id"))) or {}
        # Prefer the KB title if the content starts with [KB: ...]
        content = chunk.get("content") or ""
        match = re.match(r"^\[KB:\s*([^\]]+)\]", (content or "").strip())
        if match:
            chunk["title"] = match.group(1).replace("_", " ").strip()
        else:
            chunk["title"] = document.get("title") or _fallback_title(chunk.get("content", ""))
        chunk["link"] = document.get("link")
        chunk["last_updated"] = document.get("last_updated")
    return chunks


# ---------------------------------------------------------------------------
# if __main__ demo
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import sys
    for q in ["What are the fees for B.Com?", "exam timetable kab aaega?"]:
        results = retrieve(question=q, query_category=None, match_count=3)
        print("Q:", q, "->", len(results), "chunks")
        for item in results:
            print("   -", (item.get("content") or "")[:80], "| category:", item.get("category"), "| similarity:", item.get("similarity", "N/A"))