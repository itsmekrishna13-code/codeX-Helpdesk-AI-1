"""Shared pytest setup: make the repo root, backend package and scripts importable."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

for path in (ROOT / "backend", ROOT / "scripts", ROOT):
    entry = str(path)
    if entry not in sys.path:
        sys.path.insert(0, entry)
