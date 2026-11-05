"""API contract tests — response shapes, validation and graceful degradation.

Every test runs without network access: Supabase and LLM calls are patched or
short-circuited by the absence of configuration.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

import app.main as main_module
import scripts.cache as cache_module
import scripts.chat_logger as logger_module
import scripts.rag as rag_module
from app.main import app


@pytest.fixture(autouse=True)
def _reset_state():
    """Keep the module-level cache and rate limiter clean between tests."""
    cache_module.cache_clear()
    main_module.rate_limiter._requests.clear()
    yield
    cache_module.cache_clear()
    main_module.rate_limiter._requests.clear()


@pytest.fixture
def client() -> TestClient:
    return TestClient(app, raise_server_exceptions=False)


def _fake_result(**overrides) -> dict:
    result = {
        "answer": "B.Com fees are 15000 per year.",
        "sources": [
            {
                "id": "1",
                "content": "B.Com fees 15000",
                "category": "fees",
                "title": "Fee structure",
                "link": None,
                "last_updated": None,
            },
        ],
        "category": "fees",
        "language": "en",
        "llm_provider": "groq",
        "guardrail_passed": True,
        "confidence": 0.8,
        "follow_ups": ["How can I pay the fees?"],
    }
    result.update(overrides)
    return result


class TestHealth:
    def test_health_shape(self, client: TestClient) -> None:
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        body = response.json()
        assert body["status"] == "ok"
        assert body["checks"]["server"] == "ok"
        assert "supabase" in body["checks"]
        assert "cache" in body["checks"]

    def test_root_health_alias(self, client: TestClient) -> None:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"

    def test_version_exposes_no_secrets(self, client: TestClient) -> None:
        response = client.get("/version")
        assert response.status_code == 200
        body = response.json()
        assert body["version"]
        assert "commit" in body
        text = response.text.lower()
        assert "key" not in text
        assert "secret" not in text


class TestSmalltalkFastPath:
    @pytest.mark.parametrize(
        ("question", "language"),
        [("thanks", "en"), ("धन्यवाद", "hi"), ("bye", "en"), ("who are you", "en"), ("what can you do", "mr")],
    )
    def test_smalltalk_never_calls_the_llm(
        self, client: TestClient, monkeypatch, question: str, language: str
    ) -> None:
        def boom(question: str, **kwargs) -> dict:
            raise AssertionError("smalltalk must not reach retrieval or the LLM")

        monkeypatch.setattr(rag_module, "rag_answer", boom)

        response = client.post("/api/v1/chat", json={"question": question, "language": language})

        assert response.status_code == 200
        body = response.json()
        assert body["category"] == "smalltalk"
        assert body["llm_provider"] == "smalltalk"
        assert body["sources"] == []
        assert body["guardrail_passed"] is True
        assert body["answer"].strip()

    def test_greeting_still_wins_over_smalltalk(self, client: TestClient) -> None:
        body = client.post("/api/v1/chat", json={"question": "hi"}).json()
        assert body["category"] == "greeting"
        assert "Sample University" in body["answer"]


class TestChatContract:
    def test_success_shape(self, client: TestClient, monkeypatch) -> None:
        monkeypatch.setattr(rag_module, "rag_answer", lambda question, **kwargs: _fake_result())
        monkeypatch.setattr(logger_module, "log_chat", lambda **kwargs: "42")

        response = client.post(
            "/api/v1/chat",
            json={"question": "What are the fees for B.Com?", "session_id": "abc"},
        )

        assert response.status_code == 200
        body = response.json()
        assert set(body) == {
            "answer",
            "sources",
            "category",
            "llm_provider",
            "guardrail_passed",
            "cached",
            "latency_ms",
            "language",
            "confidence",
            "follow_ups",
            "chat_log_id",
        }
        assert body["answer"].startswith("B.Com fees")
        assert body["sources"][0]["category"] == "fees"
        assert body["sources"][0]["title"] == "Fee structure"
        assert body["confidence"] == 0.8
        assert body["follow_ups"] == ["How can I pay the fees?"]
        assert body["cached"] is False

    def test_second_identical_request_is_cached(self, client: TestClient, monkeypatch) -> None:
        calls = {"count": 0}

        def fake_answer(question: str, **kwargs) -> dict:
            calls["count"] += 1
            return _fake_result()

        monkeypatch.setattr(rag_module, "rag_answer", fake_answer)
        monkeypatch.setattr(logger_module, "log_chat", lambda **kwargs: "42")

        payload = {"question": "What are the fees for B.Com?"}
        first = client.post("/api/v1/chat", json=payload).json()
        second = client.post("/api/v1/chat", json=payload).json()

        assert calls["count"] == 1
        assert first["cached"] is False
        assert second["cached"] is True
        assert second["answer"] == first["answer"]
        assert second["confidence"] == 0.8

    def test_cache_is_language_aware(self, client: TestClient, monkeypatch) -> None:
        calls = {"count": 0}

        def fake_answer(question: str, **kwargs) -> dict:
            calls["count"] += 1
            return _fake_result(language=kwargs.get("ui_language") or "en")

        monkeypatch.setattr(rag_module, "rag_answer", fake_answer)
        monkeypatch.setattr(logger_module, "log_chat", lambda **kwargs: "42")

        payload = {"question": "What are the fees for B.Com?"}
        client.post("/api/v1/chat", json={**payload, "language": "en"})
        client.post("/api/v1/chat", json={**payload, "language": "hi"})

        assert calls["count"] == 2

    def test_ungrounded_answer_is_not_cached(self, client: TestClient, monkeypatch) -> None:
        calls = {"count": 0}

        def fake_answer(question: str, **kwargs) -> dict:
            calls["count"] += 1
            return _fake_result(guardrail_passed=False, sources=[], llm_provider="none")

        monkeypatch.setattr(rag_module, "rag_answer", fake_answer)
        monkeypatch.setattr(logger_module, "log_chat", lambda **kwargs: "42")

        payload = {"question": "Who won the world cup?"}
        client.post("/api/v1/chat", json=payload)
        client.post("/api/v1/chat", json=payload)

        assert calls["count"] == 2

    def test_empty_question_is_rejected(self, client: TestClient) -> None:
        response = client.post("/api/v1/chat", json={"question": ""})
        assert response.status_code == 422

    def test_overlong_question_is_rejected(self, client: TestClient) -> None:
        response = client.post("/api/v1/chat", json={"question": "a" * 501})
        assert response.status_code == 422

    def test_downstream_failure_is_not_leaked(self, client: TestClient, monkeypatch) -> None:
        def boom(question: str, **kwargs) -> dict:
            raise RuntimeError("secret internal detail")

        monkeypatch.setattr(rag_module, "rag_answer", boom)

        response = client.post("/api/v1/chat", json={"question": "What are the fees?"})

        assert response.status_code == 500
        body = response.json()
        assert body["error"] == "internal_server_error"
        assert body["request_id"]
        assert "secret internal detail" not in response.text


class TestOtherEndpoints:
    def test_notices_degrades_to_empty_list(self, client: TestClient) -> None:
        response = client.get("/api/v1/notices")
        assert response.status_code == 200
        body = response.json()
        assert body["notices"] == []
        assert body["total"] == 0

    def test_analytics_without_secret_is_unavailable(self, client: TestClient) -> None:
        response = client.get("/api/v1/analytics")
        assert response.status_code == 200
        body = response.json()
        assert body["status"] == "unavailable"

    def test_feedback_validates_rating(self, client: TestClient) -> None:
        response = client.post(
            "/api/v1/feedback",
            json={
                "session_id": "s1",
                "question": "q",
                "answer": "a",
                "rating": "sideways",
            },
        )
        assert response.status_code == 200
        body = response.json()
        assert body["status"] == "error"
        assert "rating" in body["detail"]

    def test_feedback_missing_fields_is_safe(self, client: TestClient) -> None:
        response = client.post("/api/v1/feedback", json={})
        assert response.status_code == 200
        assert response.json()["status"] == "error"

    def test_feedback_with_chat_log_id_persists(self, client: TestClient, monkeypatch) -> None:
        import httpx as httpx_module

        class FakeResponse:
            status_code = 201
            text = ""

            def json(self) -> list:
                return [{"id": 99}]

        posted: dict = {}

        def fake_post(url, **kwargs):
            posted["url"] = url
            posted["json"] = kwargs.get("json")
            return FakeResponse()

        monkeypatch.setattr(httpx_module, "post", fake_post)

        response = client.post(
            "/api/v1/feedback",
            json={
                "session_id": "s1",
                "question": "q",
                "answer": "a",
                "rating": "up",
                "chat_log_id": "42",
            },
        )

        assert response.status_code == 200
        assert response.json() == {"status": "ok", "feedback_id": 99}
        assert posted["json"] == {"chat_log_id": 42, "rating": "up"}
        assert posted["url"].endswith("/rest/v1/feedback")

    def test_feedback_tolerates_empty_insert_body(self, client: TestClient, monkeypatch) -> None:
        import httpx as httpx_module

        class FakeResponse:
            status_code = 201
            text = ""

            def json(self):
                raise ValueError("no body")

        monkeypatch.setattr(httpx_module, "post", lambda *a, **k: FakeResponse())

        response = client.post(
            "/api/v1/feedback",
            json={
                "session_id": "s1",
                "question": "q",
                "answer": "a",
                "rating": "down",
                "chat_log_id": 7,
            },
        )

        assert response.status_code == 200
        assert response.json() == {"status": "ok", "feedback_id": None}

    def test_cache_stats_endpoint(self, client: TestClient) -> None:
        response = client.get("/api/v1/cache/stats")
        assert response.status_code == 200
        assert "size" in response.json()
