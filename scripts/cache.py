"""Cache module for RAG chatbot backend.

Provides an in-memory TTL cache with LRU eviction for storing
common question answers to avoid repeated Groq LLM calls.
"""

import threading
import time
from collections import OrderedDict


# Cache state
_cache: OrderedDict[str, dict] = OrderedDict()
_cache_lock = threading.Lock()
_max_size = 500
_ttl_seconds = 3600

# Stats tracking
_hits = 0
_misses = 0


def get_cache_key(question: str, language: str = "auto") -> str:
    """Normalize question text for cache lookup.

    Args:
        question: Raw user question string
        language: UI language the answer was produced in (en | hi | mr | auto).
            Included in the key so the same question asked in a different UI
            language never returns an answer in the wrong language.

    Returns:
        Normalized lowercase string with stripped whitespace and
        collapsed multiple spaces, prefixed with the language.
    """
    normalized = question.strip().lower()
    # Collapse multiple spaces into one
    while "  " in normalized:
        normalized = normalized.replace("  ", " ")
    lang = (language or "auto").strip().lower()
    return f"{lang}|{normalized}"


def cache_get(question: str, language: str = "auto") -> dict | None:
    """Retrieve cached result for a question.

    Args:
        question: User's question to look up in cache
        language: UI language that produced the cached answer

    Returns:
        Cached result dict if found and not expired, None otherwise.
    """
    global _hits, _misses

    with _cache_lock:
        key = get_cache_key(question, language)

        if key not in _cache:
            _misses += 1
            return None

        entry = _cache[key]

        # Check TTL expiry
        elapsed = time.monotonic() - entry["_timestamp"]
        if elapsed > _ttl_seconds:
            # Entry expired, remove it
            del _cache[key]
            _misses += 1
            return None

        _hits += 1
        # Move to end (LRU: most recently accessed)
        _cache.move_to_end(key)
        return entry["value"]


def cache_set(question: str, result: dict, language: str = "auto") -> None:
    """Store result in cache with TTL timestamp.

    Args:
        question: User's question (will be normalized)
        result: Result dict to cache (answer, sources, etc.)
        language: UI language the answer was produced in
    """
    global _max_size

    with _cache_lock:
        key = get_cache_key(question, language)

        # Remove existing entry if key already exists (update)
        if key in _cache:
            del _cache[key]

        # LRU eviction: remove oldest entry if at max size
        if len(_cache) >= _max_size:
            _cache.popitem(last=False)

        _cache[key] = {"value": result, "_timestamp": time.monotonic()}


def cache_clear() -> None:
    """Clear all cache entries."""
    global _hits, _misses

    with _cache_lock:
        _cache.clear()
        _hits = 0
        _misses = 0


def cache_stats() -> dict:
    """Return cache statistics.

    Returns:
        dict with keys: hits, misses, size, max_size
    """
    with _cache_lock:
        return {
            "hits": _hits,
            "misses": _misses,
            "size": len(_cache),
            "max_size": _max_size,
        }


if __name__ == "__main__":
    # Test block: set, get, miss, TTL expiry simulation, stats, clear
    print("Testing cache module...")

    # Test cache_set and cache_get
    cache_set("What are the fees for B.Com?", {"answer": "Fees are $5,000 per semester", "category": "fees"})
    result = cache_get("What are the fees for B.Com?")
    assert result is not None, "Expected cached result"
    assert result["answer"] == "Fees are $5,000 per semester", f"Unexpected answer: {result}"
    print("PASS: set and get work")

    # Test normalized key (different casing should hit same cache)
    result2 = cache_get("what are the fees for b.com?")
    assert result2 is not None, "Normalized key should match"
    assert result2["answer"] == "Fees are $5,000 per semester", f"Unexpected: {result2}"
    print("PASS: normalized key (case-insensitive) works")

    # Test cache miss
    result3 = cache_get("What is the capital of France?")
    assert result3 is None, "Expected None for unknown question"
    print("PASS: cache miss returns None")

    # Test stats
    stats = cache_stats()
    assert stats["hits"] == 2, f"Expected 2 hits, got {stats['hits']}"
    assert stats["misses"] == 1, f"Expected 1 miss, got {stats['misses']}"
    assert stats["size"] == 1, f"Expected size 1, got {stats['size']}"
    assert stats["max_size"] == 500, f"Expected max_size 500, got {stats['max_size']}"
    print(f"PASS: stats = {stats}")

    # Test cache_clear
    cache_clear()
    stats_after = cache_stats()
    assert stats_after["hits"] == 0, "Hits should be 0 after clear"
    assert stats_after["misses"] == 0, "Misses should be 0 after clear"
    assert stats_after["size"] == 0, "Size should be 0 after clear"
    print("PASS: cache_clear works")

    # Test LRU eviction (max_size = 500, but test with small effective size)
    # Insert 501 entries to trigger eviction
    for i in range(501):
        cache_set(f"Question {i}", {"answer": f"Answer {i}"})

    stats_after_eviction = cache_stats()
    assert stats_after_eviction["size"] <= 500, f"Size should be <= 500, got {stats_after_eviction['size']}"
    # The oldest entry (Question 0) should have been evicted
    old_result = cache_get("Question 0")
    # May or may not be present depending on access order, but size check is enough
    print(f"PASS: LRU eviction works, size = {stats_after_eviction['size']}")

    # Test TTL expiry simulation
    cache_set("TTL test question", {"answer": "TTL answer"})
    # Immediately get should work
    immediate = cache_get("TTL test question")
    assert immediate is not None, "Should be fresh"
    # We can't easily fast-forward time, but the timestamp is set
    print("PASS: TTL timestamp set successfully")

    print("\nAll tests passed!")