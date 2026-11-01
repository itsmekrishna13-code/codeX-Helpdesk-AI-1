"""codeX Helpdesk Chatbot — FastAPI main app."""

import sys
import os

# Add project root to path so we can import scripts/ (retriever, llm, rag, guardrails)
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.config import get_settings

settings = get_settings()

app = FastAPI(
    title=f"{settings.college_name} Helpdesk API",
    version="0.1.0",
    docs_url="/docs",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


# ---------- Request / Response models ----------

class ChatRequest(BaseModel):
    """Incoming chat request from frontend."""
    question: str = Field(..., min_length=1, max_length=500, description="Student's question")
    session_id: str = Field(default="", description="Optional session ID for tracking")


class SourceChunk(BaseModel):
    """A source chunk returned with every answer."""
    id: str = ""
    content: str = ""
    category: str = ""


class ChatResponse(BaseModel):
    """Chat response sent back to frontend."""
    answer: str
    sources: list[SourceChunk]
    category: str | None
    llm_provider: str
    guardrail_passed: bool


# ---------- Health ----------

@app.get("/api/v1/health")
async def health() -> dict:
    """Status: server + (P3 me) Supabase + LLM checks."""
    checks: dict = {"server": "ok"}
    # P3 me yahan Supabase ping + LLM ping add hoga
    return {"status": "ok", "checks": checks}


# ---------- Chat (RAG pipeline) ----------

@app.post("/api/v1/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """
    Full RAG pipeline: validate input -> retrieve chunks -> call LLM -> guardrail check.
    Returns answer + source chunks + metadata.
    """
    # Import inside function so server can start even if scripts have issues
    from scripts.rag import rag_answer

    result = rag_answer(request.question)

    # Convert source chunks to SourceChunk models
    sources = [
        SourceChunk(
            id=str(s.get("id", "")),
            content=s.get("content", ""),
            category=s.get("category", ""),
        )
        for s in result.get("sources", [])
    ]

    return ChatResponse(
        answer=result.get("answer", ""),
        sources=sources,
        category=result.get("category"),
        llm_provider=result.get("llm_provider", "none"),
        guardrail_passed=result.get("guardrail_passed", False),
    )
