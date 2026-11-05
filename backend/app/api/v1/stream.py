"""codeX — P4: POST /api/v1/chat/stream — SSE streaming endpoint.

Runs the existing RAG pipeline and streams events via text/event-stream.
Events:
  - answer: partial/final answer chunk
  - sources: list of source chunks
  - done: streaming complete
  - error: clean error event (never raises HTTP)

Design: never raises, always yields at least one event, falls back to safe
defaults on any exception — consistent with codeX P4 patterns.
"""

import json
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/v1", tags=["stream"])


class ChatStreamRequest(BaseModel):
    """Validated chat request for streaming endpoint."""
    question: str = Field(
        ..., min_length=1, max_length=500,
        description="Student's question"
    )
    session_id: str = Field(
        default="", description="Optional session ID for tracking"
    )
    language: str = Field(
        default="auto", description="UI language: en | hi | mr | auto"
    )


@router.post("/chat/stream")
async def chat_stream(payload: ChatStreamRequest):
    """Run RAG and return its answer, sources, and completion as SSE events."""
    async def events():
        from scripts.rag import rag_answer
        from scripts.guardrails import validate_input
        from app.config import get_settings

        settings = get_settings()
        validation = validate_input(payload.question[: settings.max_input_chars])
        if not validation["valid"]:
            yield "event: error\ndata: " + json.dumps({"message": validation.get("error", "Invalid input")}) + "\n\n"
            return

        try:
            result = rag_answer(validation["cleaned"], ui_language=payload.language or "auto")
            if not result.get("guardrail_passed"):
                yield "event: error\ndata: " + json.dumps({"message": result.get("answer", "Unable to answer")}, ensure_ascii=False) + "\n\n"
                return
            yield "event: answer\ndata: " + json.dumps({"content": result.get("answer", "")}, ensure_ascii=False) + "\n\n"
            yield "event: sources\ndata: " + json.dumps({"content": result.get("sources", [])}, ensure_ascii=False) + "\n\n"
            yield "event: done\ndata: " + json.dumps(
                {
                    "status": "complete",
                    "language": result.get("language", "en"),
                    "confidence": result.get("confidence", 0.0),
                    "follow_ups": result.get("follow_ups", []),
                    "category": result.get("category"),
                },
                ensure_ascii=False,
            ) + "\n\n"
        except Exception:
            yield "event: error\ndata: {\"message\":\"Unable to process request\"}\n\n"

    return StreamingResponse(events(), media_type="text/event-stream")