"""Anonymity guard: no institution-identifying string may ship in the repo."""

from __future__ import annotations

from check_anonymity import find_violations


def test_no_banned_terms_in_tracked_files() -> None:
    violations = find_violations()
    formatted = "\n".join(f"{path}:{line}: {text}" for path, line, text in violations[:20])
    assert violations == [], f"Banned terms found:\n{formatted}"
