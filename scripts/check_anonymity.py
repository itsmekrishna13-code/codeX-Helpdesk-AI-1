"""check_anonymity.py — fail if institution-identifying strings are present.

The submission must present the project as "Sample University". This script
scans repository text files and exits non-zero when a banned term is found, so
it can run in CI and as a pytest test.

Usage:
    py scripts/check_anonymity.py
    py scripts/check_anonymity.py --verbose
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Case-insensitive substrings that must never appear in submission material.
BANNED_TERMS = (
    "birla",
    "bkbck",
    "kalyan",
    "bkbirlacollege",
)

TEXT_SUFFIXES = {
    ".py", ".md", ".txt", ".json", ".jsonl", ".sql", ".yml", ".yaml",
    ".toml", ".ini", ".cfg", ".html", ".js", ".ts", ".css", ".env", ".example",
}

SKIP_DIRS = {
    ".git", "__pycache__", "node_modules", ".venv", "venv",
    ".pytest_cache", ".mypy_cache", ".ruff_cache", "data",
}

SKIP_FILES = {
    "scripts/anonymize_chunks.py",  # must name the terms it replaces
    "scripts/check_anonymity.py",    # defines the banned terms
}

# Files that are allowed to name the banned terms (this checker itself).
SELF = Path(__file__).resolve()


def tracked_files() -> list[Path]:
    """Return git-tracked files, or a filesystem walk when git is unavailable."""
    try:
        output = subprocess.run(
            ["git", "ls-files", "-z"],
            cwd=ROOT,
            capture_output=True,
            check=True,
        ).stdout
        names = [name for name in output.decode("utf-8", "ignore").split("\0") if name]
        return [ROOT / name for name in names]
    except Exception:
        files: list[Path] = []
        for path in ROOT.rglob("*"):
            if path.is_file() and not any(part in SKIP_DIRS for part in path.parts):
                files.append(path)
        return files


def is_text_candidate(path: Path) -> bool:
    if path.resolve() == SELF:
        return False
    if not path.exists() or not path.is_file():
        return False
    return path.suffix.lower() in TEXT_SUFFIXES or path.name.startswith(".env")


def find_violations(files: list[Path] | None = None) -> list[tuple[str, int, str]]:
    """Return (relative_path, line_number, line) for every banned-term hit."""
    violations: list[tuple[str, int, str]] = []
    for path in files if files is not None else tracked_files():
        if not is_text_candidate(path):
            continue
        relative = str(path.relative_to(ROOT))
        normalized = relative.replace("\\", "/")
        if normalized in SKIP_FILES:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        lowered = text.lower()
        if not any(term in lowered for term in BANNED_TERMS):
            continue
        for number, line in enumerate(text.splitlines(), 1):
            if any(term in line.lower() for term in BANNED_TERMS):
                violations.append((str(path.relative_to(ROOT)), number, line.strip()[:160]))
    return violations


def main() -> int:
    parser = argparse.ArgumentParser(description="Check for institution-identifying strings")
    parser.add_argument("--verbose", action="store_true", help="print every offending line")
    args = parser.parse_args()

    violations = find_violations()
    if not violations:
        print(f"ANONYMITY OK — 0 hits for {len(BANNED_TERMS)} banned terms")
        return 0

    print(f"ANONYMITY FAILED — {len(violations)} offending line(s)")
    for relative, number, line in violations[:50] if not args.verbose else violations:
        print(f"  {relative}:{number}: {line}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
