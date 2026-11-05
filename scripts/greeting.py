"""greeting.py — Multilingual greeting detection and reply (EN / HI / MR).

Pure greetings are answered instantly with no retrieval and no LLM call.
Greeting + question falls through to normal retrieval.
"""

from __future__ import annotations

import re
from typing import Final

# Greeting keywords per language (lowercase, punctuation stripped).
_GREETINGS_EN: Final[set[str]] = {
    "hi", "hello", "hey", "good", "morning", "afternoon", "evening", "day",
    "greetings", "howdy", "there", "bot", "night",
}
_GREETINGS_HI: Final[set[str]] = {
    "नमस्ते", "नमस्कार", "हेलो", "हैलो", "राम", "सुप्रभात", "संध्या",
    "प्रभात", "प्रणाम", "शुभ",
}
_GREETINGS_MR: Final[set[str]] = {
    "नमस्कार", "नमस्ते", "राम", "सुप्रभात", "संध्या", "हलो",
}

# Romanized (Hinglish / Manglish) greetings.
_GREETINGS_ROMAN: Final[set[str]] = {
    "namaste", "namaskar", "namaskaar", "ram", "suprabhat", "hello", "hi",
    "hlo", "helloo", "hii", "hellooo",
}

# Honorifics that can accompany greetings but aren't greetings themselves.
_HONORIFICS: Final[set[str]] = {"sir", "madam", "maam", "जी", "साहब"}

# All greeting tokens including honorifics (checked per-token).
_ALL_GREETINGS: Final[set[str]] = (
    _GREETINGS_EN | _GREETINGS_HI | _GREETINGS_MR | _GREETINGS_ROMAN | _HONORIFICS
)
# Actual greeting tokens (honorifics excluded — must contain at least one real greeting).
_ACTUAL_GREETINGS: Final[set[str]] = (
    _GREETINGS_EN | _GREETINGS_HI | _GREETINGS_MR | _GREETINGS_ROMAN
)


def _normalize(text: str) -> str:
    """Lowercase, strip punctuation/emoji, collapse repeated letters."""
    t = text.lower()
    # Keep letters (incl. Devanagari), spaces; replace everything else with space.
    t = re.sub(r"[^\w\s\u0900-\u097F]", " ", t)
    # Collapse 3+ repeated letters to 2 (hiii -> hii, helloooo -> helloo).
    t = re.sub(r"([a-z])\1{2,}", r"\1\1", t)
    return re.sub(r"\s+", " ", t).strip()


def _is_devanagari(text: str) -> bool:
    return bool(re.search(r"[\u0900-\u097F]", text))


def detect_language(text: str, ui_language: str | None = None) -> str:
    """Return 'en' | 'hi' | 'mr'.

    Priority: UI language from payload > detected script/keywords > default.
    Devanagari with no UI selector defaults to Marathi (spec B2).
    """
    if ui_language in ("en", "hi", "mr"):
        return ui_language

    norm = _normalize(text)
    if _is_devanagari(norm):
        return "mr"

    for token in norm.split():
        if token in _GREETINGS_ROMAN:
            return "en"

    return "en"


def is_greeting(text: str, language: str) -> bool:
    """True only if the message is a pure greeting (no retrieval content)."""
    norm = _normalize(text)
    if not norm:
        return False

    tokens = norm.split()
    # Very long messages are not greetings.
    if len(tokens) > 4:
        return False

    # All tokens must be greetings or honorifics.
    for token in tokens:
        if token not in _ALL_GREETINGS:
            return False

    # Must contain at least one actual greeting token (not just honorific).
    return any(token in _ACTUAL_GREETINGS for token in tokens)


# Reply texts (exact — do not alter).
REPLY_EN: Final[str] = (
    "Welcome to Sample University! How can I help you today? You can ask about "
    "admissions, fees, courses, events and more."
)
REPLY_HI: Final[str] = (
    "सैंपल यूनिवर्सिटी में आपका स्वागत है! मैं आपकी कैसे मदद कर सकता हूँ? "
    "आप प्रवेश, फीस, कोर्स, इवेंट्स आदि के बारे में पूछ सकते हैं।"
)
REPLY_MR: Final[str] = (
    "सँपल युनिव्हर्सिटीमध्ये आपले स्वागत आहे! मी आपली कशी मदत करू शकतो? "
    "तुम्ही प्रवेश, फी, अभ्यासक्रम, कार्यक्रम इत्यादींबद्दल विचारू शकता."
)

_REPLIES: Final[dict[str, str]] = {"en": REPLY_EN, "hi": REPLY_HI, "mr": REPLY_MR}


def get_greeting_reply(language: str) -> str:
    """Return the welcome reply in the given language."""
    return _REPLIES.get(language, REPLY_EN)
