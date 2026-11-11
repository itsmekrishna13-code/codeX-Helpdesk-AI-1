"""Frozen-date tests for the stale-deadline handling in build_prompt()."""
from datetime import date

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
from rag import build_prompt


CHUNK = {
    "content": ("Admission 2026 timeline: applications open 01 Jun 2026 and close "
                "15 Jul 2026, merit list published 25 Jul 2026, tuition fee "
                "payment window 01-10 Aug 2026, later extended to 30 Nov 2026."),
    "category": "admission",
}


def test_before_deadline_is_open():
    prompt = build_prompt("fees and last date", [CHUNK], "en", today=date(2026, 6, 1))
    low = prompt.lower()
    assert "today's date: 01 jun 2026" in low
    assert "15 jul 2026 -> open" in low
    assert "30 nov 2026 -> open" in low
    assert "contact the admission office" in low


def test_after_deadline_is_passed():
    prompt = build_prompt("fees and last date", [CHUNK], "en", today=date(2026, 11, 11))
    low = prompt.lower()
    assert "today's date: 11 nov 2026" in low
    assert "15 jul 2026 -> passed" in low
    assert "30 nov 2026 -> open" in low


def test_default_today_is_server_clock():
    prompt = build_prompt("q", [CHUNK], "en")
    assert "Today's date:" in prompt
