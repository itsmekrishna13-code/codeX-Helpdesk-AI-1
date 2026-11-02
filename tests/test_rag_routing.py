"""Category and language routing for the RAG pipeline."""

from __future__ import annotations

import pytest

import rag


class TestDetectCategory:
    @pytest.mark.parametrize(
        "question, expected",
        [
            ("What are the fees for B.Com?", "fees"),
            ("How do I apply for admission?", "admission"),
            ("How can I apply for revaluation?", "exam"),
            ("Where can I find the exam timetable?", "calendar"),
            ("What scholarships are available?", "scholarships"),
            ("How does the placement cell help?", "placement"),
            ("What are the library rules?", "rules"),
            ("Which departments does the university have?", "departments"),
            ("बी.कॉम की फीस कितनी है?", "fees"),
            ("प्रवेश के लिए आवेदन कैसे करें?", "admission"),
            ("परीक्षेचा निकाल कधी येईल?", "exam"),
            ("वेळापत्रक कुठे मिळेल?", "calendar"),
            ("Bcom ki fees kitni hai?", "fees"),
            ("Exam kab honge?", "exam"),
            ("Timetable kahan milega?", "calendar"),
        ],
    )
    def test_routes_expected_category(self, question: str, expected: str) -> None:
        assert rag.detect_category(question) == expected

    @pytest.mark.parametrize(
        "question",
        [
            "Who won the football world cup?",
            "Tell me the stock price of Tesla.",
            "Write a poem about the sea.",
        ],
    )
    def test_returns_none_for_unknown_topic(self, question: str) -> None:
        assert rag.detect_category(question) is None


class TestDetectLanguage:
    @pytest.mark.parametrize(
        "question, expected",
        [
            ("What are the fees for B.Com?", "en"),
            ("बी.कॉम की फीस कितनी है?", "hi"),
            ("बी.कॉम ची फी किती आहे?", "mr"),
            ("Bcom ki fees kitni hai?", "hinglish"),
        ],
    )
    def test_labels_language(self, question: str, expected: str) -> None:
        assert rag.detect_language(question) == expected


class TestPrompt:
    def test_prompt_contains_anonymized_college_name(self) -> None:
        prompt = rag.build_prompt("What are the fees?", [])
        assert rag.COLLEGE_NAME in prompt
        assert "Sample University" in prompt

    def test_prompt_truncates_long_chunks(self) -> None:
        chunks = [{"content": "x" * 5000, "category": "fees"}]
        prompt = rag.build_prompt("fees", chunks)
        assert "x" * 1501 not in prompt
        assert "x" * 1500 in prompt
