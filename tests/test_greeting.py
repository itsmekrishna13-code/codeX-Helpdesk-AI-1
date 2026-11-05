"""Greeting handler: instant welcome for pure greetings (EN/HI/MR), no retrieval/LLM."""

from __future__ import annotations

import greeting

# Reply texts (must match scripts/greeting.py exactly).
REPLY_EN = (
    "Welcome to Sample University! How can I help you today? You can ask about "
    "admissions, fees, courses, events and more."
)
REPLY_HI = (
    "सैंपल यूनिवर्सिटी में आपका स्वागत है! मैं आपकी कैसे मदद कर सकता हूँ? "
    "आप प्रवेश, फीस, कोर्स, इवेंट्स आदि के बारे में पूछ सकते हैं।"
)
REPLY_MR = (
    "सँपल युनिव्हर्सिटीमध्ये आपले स्वागत आहे! मी आपली कशी मदत करू शकतो? "
    "तुम्ही प्रवेश, फी, अभ्यासक्रम, कार्यक्रम इत्यादींबद्दल विचारू शकता."
)


class TestDetectLanguage:
    def test_ui_language_priority(self) -> None:
        assert greeting.detect_language("hi", "hi") == "hi"
        assert greeting.detect_language("hello", "mr") == "mr"
        assert greeting.detect_language("namaste", "en") == "en"

    def test_auto_devanagari_defaults_mr(self) -> None:
        assert greeting.detect_language("नमस्ते", "auto") == "mr"
        assert greeting.detect_language("नमस्कार", None) == "mr"
        assert greeting.detect_language("राम राम", "auto") == "mr"

    def test_auto_romanized_defaults_en(self) -> None:
        assert greeting.detect_language("namaste", "auto") == "en"
        assert greeting.detect_language("ram ram", None) == "en"

    def test_auto_english(self) -> None:
        assert greeting.detect_language("hello", "auto") == "en"
        assert greeting.detect_language("hi there", "auto") == "en"


class TestIsGreeting:
    def test_english_greetings(self) -> None:
        assert greeting.is_greeting("hi", "en") is True
        assert greeting.is_greeting("Hello!", "en") is True
        assert greeting.is_greeting("hey", "en") is True
        assert greeting.is_greeting("good morning", "en") is True
        assert greeting.is_greeting("greetings", "en") is True
        assert greeting.is_greeting("hiii", "en") is True
        assert greeting.is_greeting("helloooo", "en") is True

    def test_hindi_greetings(self) -> None:
        assert greeting.is_greeting("नमस्ते", "hi") is True
        assert greeting.is_greeting("नमस्कार", "hi") is True
        assert greeting.is_greeting("राम राम", "hi") is True

    def test_marathi_greetings(self) -> None:
        assert greeting.is_greeting("नमस्कार", "mr") is True
        assert greeting.is_greeting("राम राम", "mr") is True

    def test_not_a_greeting(self) -> None:
        assert greeting.is_greeting("what are the fees", "en") is False
        assert greeting.is_greeting("bcom fees", "en") is False
        assert greeting.is_greeting("admission process", "en") is False
        assert greeting.is_greeting("upcoming events", "en") is False
        assert greeting.is_greeting("hi what are the fees", "en") is False  # greeting + question
        assert greeting.is_greeting("hello bcom fees", "en") is False  # greeting + question
        assert greeting.is_greeting("hi-fi fees", "en") is False  # hyphenated non-greeting
        assert greeting.is_greeting("", "en") is False

    def test_too_long_is_not_greeting(self) -> None:
        assert greeting.is_greeting("hi there how are you doing today friend", "en") is False


class TestGetGreetingReply:
    def test_en_reply(self) -> None:
        assert greeting.get_greeting_reply("en") == REPLY_EN

    def test_hi_reply(self) -> None:
        assert greeting.get_greeting_reply("hi") == REPLY_HI

    def test_mr_reply(self) -> None:
        assert greeting.get_greeting_reply("mr") == REPLY_MR

    def test_unknown_defaults_en(self) -> None:
        assert greeting.get_greeting_reply("fr") == REPLY_EN
        assert greeting.get_greeting_reply("") == REPLY_EN
