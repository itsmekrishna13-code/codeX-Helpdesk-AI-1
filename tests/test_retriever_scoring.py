"""Lexical retrieval scoring — no network calls."""

from __future__ import annotations

import retriever


class TestTokens:
    def test_drops_stopwords_and_short_fragments(self) -> None:
        tokens = retriever._tokens("What are the fees for B.Com in my college?")
        assert "what" not in tokens
        assert "the" not in tokens
        assert "fees" in tokens
        assert "college" in tokens

    def test_handles_devanagari(self) -> None:
        tokens = retriever._tokens("बी.कॉम ची फी किती आहे?")
        assert any(token for token in tokens if "\u0900" <= token[0] <= "\u097f")


class TestScoreChunk:
    QUESTION = "What are the fees for B.Com?"

    def test_relevant_chunk_scores_higher(self) -> None:
        relevant = retriever.score_chunk(
            self.QUESTION, "Fees structure for B.Com: tuition 15000 per year."
        )
        irrelevant = retriever.score_chunk(
            self.QUESTION, "The library remains open until 8 pm on weekdays."
        )
        assert relevant > irrelevant

    def test_empty_question_scores_zero(self) -> None:
        assert retriever.score_chunk("", "Fees structure for B.Com") == 0

    def test_empty_content_scores_zero(self) -> None:
        assert retriever.score_chunk(self.QUESTION, "") == 0


class TestRetrieve:
    def test_falls_back_to_kb_json_without_credentials(self, monkeypatch) -> None:
        """Missing Supabase credentials must degrade to backend/data/kb.json."""
        monkeypatch.setattr(retriever, "SUPABASE_URL", "")
        monkeypatch.setattr(retriever, "SUPABASE_SERVICE_KEY", "")
        result = retriever.retrieve(question="What are the fees?")
        assert result, "kb.json fallback should return chunks"
        assert all(chunk.get("content") for chunk in result)
        assert any(str(chunk.get("id", "")).startswith("kb_") for chunk in result)

    def test_ranks_and_truncates(self, monkeypatch) -> None:
        rows = [
            {"id": "1", "content": "Library timings and borrowing rules.", "category": "rules"},
            {"id": "2", "content": "B.Com tuition fees are listed below.", "category": "fees"},
            {"id": "3", "content": "Fees for B.Sc programs are also listed.", "category": "fees"},
            {"id": "4", "content": "Sports day photographs.", "category": "about"},
        ]
        monkeypatch.setattr(retriever, "_fetch_candidates", lambda category: rows)

        result = retriever.retrieve(question="B.Com fees", match_count=2)

        assert len(result) == 2
        assert result[0]["id"] == "2"

    def test_falls_back_when_category_is_empty(self, monkeypatch) -> None:
        rows = [{"id": "9", "content": "Fees structure for all programs.", "category": "fees"}]

        def fake_fetch(category):
            return [] if category == "exam" else rows

        monkeypatch.setattr(retriever, "_fetch_candidates", fake_fetch)
        result = retriever.retrieve(question="fees", query_category="exam", match_count=3)
        assert [row["id"] for row in result] == ["9"]
