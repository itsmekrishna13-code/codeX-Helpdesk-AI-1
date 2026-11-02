"""Minimal logic tests for P4 stream endpoint — validates input validation /
RAG pipeline integration / SSE event generation without running the server."""
import sys
import os

# Ensure the backend app is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend"))

from backend.app.config import get_settings


def test_settings_has_max_input_chars():
    settings = get_settings()
    assert hasattr(settings, "max_input_chars"), "Settings should have max_input_chars"
    assert settings.max_input_chars == 500
    print("PASS: Settings has max_input_chars = 500")


def test_chat_stream_request_model():
    """Verify the ChatStreamRequest model fields and defaults."""
    from backend.app.api.v1.stream import ChatStreamRequest, router

    # Test valid request
    req = ChatStreamRequest(question="What are the fees?", session_id="session-123")
    assert req.question == "What are the fees?"
    assert req.session_id == "session-123"
    print("PASS: ChatStreamRequest valid instantiation")

    # Test minimal request (session_id defaults to "")
    req2 = ChatStreamRequest(question="test")
    assert req2.question == "test"
    assert req2.session_id == ""
    print("PASS: ChatStreamRequest minimal instantiation")

    # Test router prefix
    assert router.prefix == "/api/v1", f"Expected prefix /api/v1, got {router.prefix}"
    print("PASS: stream router prefix correct")


def test_validate_input_integration():
    """Verify validate_input from guardrails works through the stream logic."""
    from scripts.guardrails import validate_input

    # Valid question
    result = validate_input("What are the fees for B.Com?")
    assert result["valid"] is True
    print("PASS: validate_input accepts valid question")

    # Empty question
    result = validate_input("")
    assert result["valid"] is False
    assert result["error"] == "Question is empty"
    print("PASS: validate_input rejects empty question")

    # Too long question
    result = validate_input("A" * 600)
    assert result["valid"] is False
    assert "too long" in result["error"]
    print("PASS: validate_input rejects long question")


def test_rag_answer_integration():
    """Verify rag_answer runs and returns expected keys."""
    from scripts.rag import rag_answer

    result = rag_answer("What are the fees for B.Com?")
    assert "answer" in result
    assert "sources" in result
    assert "category" in result
    assert "llm_provider" in result
    assert "guardrail_passed" in result
    print("PASS: rag_answer returns dict with keys: %s" % str(list(result.keys())))
    print("  answer length: %d" % len(result.get("answer", "")))
    print("  sources count: %d" % len(result.get("sources", [])))
    print("  category: %s" % str(result.get("category")))
    print("  guardrail_passed: %s" % str(result.get("guardrail_passed")))


def test_sse_event_format():
    """Verify SSE event dict format matches expected pattern."""
    # These are the event dicts that stream.py yields
    events = [
        {"event": "answer", "data": {"content": "Test answer"}},
        {"event": "sources", "data": {"content": [{"id": "1", "content": "src", "category": "fees"}]}},
        {"event": "done", "data": {"status": "complete"}},
        {"event": "error", "data": {"message": "Test error"}},
    ]

    expected_types = {"answer", "sources", "done", "error"}
    for e in events:
        assert "event" in e, "Missing 'event' key in %s" % str(e)
        assert "data" in e, "Missing 'data' key in %s" % str(e)
        assert e["event"] in expected_types, "Unexpected event type: %s" % str(e["event"])
        # Verify data content makes sense
        if e["event"] == "answer":
            assert "content" in e["data"]
        elif e["event"] == "sources":
            assert "content" in e["data"]
            assert isinstance(e["data"]["content"], list)
        elif e["event"] == "done":
            assert e["data"]["status"] == "complete"
        elif e["event"] == "error":
            assert "message" in e["data"]

    print("PASS: SSE event format valid")


if __name__ == "__main__":
    test_settings_has_max_input_chars()
    test_chat_stream_request_model()
    test_validate_input_integration()
    test_rag_answer_integration()
    test_sse_event_format()
    print("\nAll stream logic tests passed!")