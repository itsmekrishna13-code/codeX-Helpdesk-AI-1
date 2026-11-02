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
            {"id": "1", "content": "B.Com fees 15000", "category": "fees"},
        ],
        "category": "fees",
        "language": "en",
        "llm_provider": "groq",
        "guardrail_passed": True,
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


class TestChatContract:
    def test_success_shape(self, client: TestClient, monkeypatch) -> None:
        monkeypatch.setattr(rag_module, "rag_answer", lambda question: _fake_result())
        monkeypatch.setattr(logger_module, "log_chat", lambda **kwargs: True)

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
        }
        assert body["answer"].startswith("B.Com fees")
        assert body["sources"][0]["category"] == "fees"
        assert body["cached"] is False

    def test_second_identical_request_is_cached(self, client: TestClient, monkeypatch) -> None:
        calls = {"count": 0}

        def fake_answer(question: str) -> dict:
            calls["count"] += 1
            return _fake_result()

        monkeypatch.setattr(rag_module, "rag_answer", fake_answer)
        monkeypatch.setattr(logger_module, "log_chat", lambda **kwargs: True)

        payload = {"question": "What are the fees for B.Com?"}
        first = client.post("/api/v1/chat", json=payload).json()
        second = client.post("/api/v1/chat", json=payload).json()

        assert calls["count"] == 1
        assert first["cached"] is False
        assert second["cached"] is True
        assert second["answer"] == first["answer"]

    def test_ungrounded_answer_is_not_cached(self, client: TestClient, monkeypatch) -> None:
        calls = {"count": 0}

        def fake_answer(question: str) -> dict:
            calls["count"] += 1
            return _fake_result(guardrail_passed=False, sources=[], llm_provider="none")

        monkeypatch.setattr(rag_module, "rag_answer", fake_answer)
        monkeypatch.setattr(logger_module, "log_chat", lambda **kwargs: True)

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

    def test_internal_error_is_not_leaked(self, client: TestClient, monkeypatch) -> None:
        def boom(question: str) -> dict:
            raise RuntimeError("secret internal detail")

        monkeypatch.setattr(rag_module, "rag_answer", boom)

        response = client.post("/api/v1/chat", json={"question": "What are the fees?"})

        assert response.status_code == 500
        body = response.json()
        assert body["error"] == "internal_server_error"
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

    def test_cache_stats_endpoint(self, client: TestClient) -> None:
        response = client.get("/api/v1/cache/stats")
        assert response.status_code == 200
        assert "size" in response.json()
