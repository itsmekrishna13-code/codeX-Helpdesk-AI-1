"""Guardrail behaviour: input validation, off-topic filtering, personal records."""

from __future__ import annotations

import pytest

from guardrails import (
    asks_for_personal_record,
    check_guardrail,
    is_off_topic,
    validate_input,
)


class TestValidateInput:
    def test_accepts_normal_question(self) -> None:
        result = validate_input("What are the fees for B.Com?")
        assert result["valid"] is True
        assert result["error"] is None
        assert result["cleaned"] == "What are the fees for B.Com?"

    def test_rejects_empty_and_whitespace(self) -> None:
        assert validate_input("")["valid"] is False
        assert validate_input("   ")["valid"] is False

    def test_rejects_overlong_input(self) -> None:
        result = validate_input("a" * 501)
        assert result["valid"] is False
        assert "too long" in result["error"].lower()

    def test_strips_html_and_quote_characters(self) -> None:
        result = validate_input('<script>"fees"</script>')
        assert result["valid"] is True
        assert "<" not in result["cleaned"]
        assert '"' not in result["cleaned"]


class TestCheckGuardrail:
    SOURCES = [{"id": "1", "content": "B.Com fees are 15000 per year", "category": "fees"}]

    def test_passes_grounded_answer(self) -> None:
        result = check_guardrail("B.Com fees are 15000 per year.", self.SOURCES)
        assert result["passed"] is True

    def test_fails_without_sources(self) -> None:
        result = check_guardrail("B.Com fees are 15000 per year.", [])
        assert result["passed"] is False
        assert result["fallback_answer"]

    def test_fails_on_empty_answer(self) -> None:
        result = check_guardrail("", self.SOURCES)
        assert result["passed"] is False

    def test_allows_explicit_dont_know(self) -> None:
        result = check_guardrail(
            "I don't have that information in the university database.", self.SOURCES
        )
        assert result["passed"] is True

    @pytest.mark.parametrize(
        "failure_message",
        [
            "I'm sorry, I couldn't get a response from the AI. Please try again.",
            "The AI service is busy right now. Please try again in a moment.",
        ],
    )
    def test_provider_failure_is_not_treated_as_answer(self, failure_message: str) -> None:
        result = check_guardrail(failure_message, self.SOURCES)
        assert result["passed"] is False
        assert "busy" in result["fallback_answer"].lower()


class TestScopeFilters:
    @pytest.mark.parametrize(
        "question",
        [
            "Who won the football world cup?",
            "What is the weather in Mumbai today?",
            "Tell me the stock price of Tesla.",
            "Tell me a joke.",
        ],
    )
    def test_off_topic_detected(self, question: str) -> None:
        assert is_off_topic(question) is True

    @pytest.mark.parametrize(
        "question",
        [
            "What are the fees for B.Com?",
            "Where can I find the exam timetable?",
            "How do I apply for admission?",
        ],
    )
    def test_on_topic_not_flagged(self, question: str) -> None:
        assert is_off_topic(question) is False

    @pytest.mark.parametrize(
        "question",
        [
            "What is my current attendance percentage?",
            "Show me my marks",
            "What is my result?",
        ],
    )
    def test_personal_record_requests_detected(self, question: str) -> None:
        assert asks_for_personal_record(question) is True

    @pytest.mark.parametrize(
        "question",
        [
            "What are the minimum attendance rules?",
            "Where can I check degree results?",
        ],
    )
    def test_general_policy_questions_are_allowed(self, question: str) -> None:
        assert asks_for_personal_record(question) is False
