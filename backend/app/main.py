"""codeX Helpdesk Chatbot — FastAPI main app (P3: Reliability)."""

import sys
import os
import time
import uuid
import threading

# Add project root to path so we can import scripts/ (retriever, llm, rag, guardrails)
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.config import get_settings
from app.api.v1.analytics import router as analytics_router
from app.api.v1.feedback import router as feedback_router
from app.api.v1.admin import router as admin_router
from app.api.v1.notices import router as notices_router
from app.api.v1.stream import router as stream_router

settings = get_settings()

app = FastAPI(
    title=f"{settings.college_name} Helpdesk API",
    version="0.2.0",
    docs_url="/docs",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

app.include_router(analytics_router)
app.include_router(feedback_router)
app.include_router(admin_router)
app.include_router(notices_router)
app.include_router(stream_router)


# ---------- Rate Limiter (in-memory, per-IP) ----------

class RateLimiter:
    """Simple in-memory rate limiter: N requests per minute per IP."""

    def __init__(self, max_requests: int = 20, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._requests: dict[str, list[float]] = {}
        self._lock = threading.Lock()

    def is_allowed(self, client_ip: str) -> tuple[bool, int]:
        """Check if request is allowed. Returns (allowed, retry_after_seconds)."""
        now = time.time()
        cutoff = now - self.window_seconds

        with self._lock:
            if client_ip not in self._requests:
                self._requests[client_ip] = []

            # Remove expired entries
            self._requests[client_ip] = [
                t for t in self._requests[client_ip] if t > cutoff
            ]

            if len(self._requests[client_ip]) >= self.max_requests:
                oldest = self._requests[client_ip][0]
                retry_after = int(self.window_seconds - (now - oldest)) + 1
                return False, retry_after

            self._requests[client_ip].append(now)
            return True, 0


rate_limiter = RateLimiter(
    max_requests=settings.rate_limit_per_min,
    window_seconds=60,
)


# ---------- Request / Response models ----------

class ChatRequest(BaseModel):
    """Incoming chat request from frontend."""
    question: str = Field(..., min_length=1, max_length=500, description="Student's question")
    session_id: str = Field(default="", description="Optional session ID for tracking")
    language: str = Field(default="auto", description="UI language: en | hi | mr | auto")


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
    cached: bool = False
    latency_ms: int = 0


class ErrorResponse(BaseModel):
    """Clean error response — raw errors kabhi nahi."""
    error: str
    detail: str = ""


# ---------- Global error handlers ----------

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Clean HTTP error responses."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": "request_failed", "detail": str(exc.detail)},
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Catch-all: never expose raw errors to the client."""
    return JSONResponse(
        status_code=500,
        content={
            "error": "internal_server_error",
            "detail": "Something went wrong. Please try again.",
        },
    )


# ---------- Middleware: rate limiting ----------

@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    """Apply rate limiting to /chat endpoint only."""
    if request.url.path == "/api/v1/chat":
        client_ip = request.client.host if request.client else "unknown"
        allowed, retry_after = rate_limiter.is_allowed(client_ip)
        if not allowed:
            return JSONResponse(
                status_code=429,
                content={
                    "error": "rate_limit_exceeded",
                    "detail": f"Too many requests. Try again in {retry_after} seconds.",
                },
                headers={"Retry-After": str(retry_after)},
            )

    response = await call_next(request)
    return response


# ---------- Health ----------

@app.get("/api/v1/health")
async def health() -> dict:
    """Status: server + Supabase + cache checks."""
    checks: dict = {"server": "ok"}

    # Supabase ping
    try:
        import httpx
        base_url = settings.supabase_url.rstrip("/")
        key = settings.supabase_service_key
        if not base_url or not key:
            checks["supabase"] = "unavailable"
        else:
            resp = httpx.get(
                base_url + "/rest/v1/chunks?select=id&limit=1",
                headers={"apikey": key, "Authorization": "Bearer " + key},
                timeout=5,
            )
            checks["supabase"] = "ok" if resp.status_code == 200 else "error"
    except Exception:
        checks["supabase"] = "unavailable"

    # Cache stats
    try:
        from scripts.cache import cache_stats
        checks["cache"] = cache_stats()
    except Exception:
        checks["cache"] = "unavailable"

    return {"status": "ok", "checks": checks}


# ---------- Cache stats endpoint ----------

@app.get("/api/v1/cache/stats")
async def cache_stats_endpoint() -> dict:
    """Return cache statistics."""
    from scripts.cache import cache_stats
    return cache_stats()


# ---------- Chat (RAG pipeline with cache + logging) ----------

@app.post("/api/v1/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """
    Full RAG pipeline: cache check -> retrieve -> LLM -> guardrail -> log.
    Returns answer + source chunks + metadata.
    """
    start_time = time.time()

    # Generate session_id if not provided
    session_id = request.session_id or str(uuid.uuid4())

    # Greeting fast-path: pure greetings answered instantly, no retrieval / LLM.
    from scripts.greeting import detect_language, is_greeting, get_greeting_reply

    lang = detect_language(request.question, request.language or "auto")
    if is_greeting(request.question, lang):
        latency_ms = int((time.time() - start_time) * 1000)
        return ChatResponse(
            answer=get_greeting_reply(lang),
            sources=[],
            category="greeting",
            llm_provider="greeting",
            guardrail_passed=True,
            cached=False,
            latency_ms=latency_ms,
        )

    # Step 1: Check cache first (skip LLM for repeated questions)
    from scripts.cache import cache_get, cache_set
    cached = cache_get(request.question)
    if cached is not None:
        latency_ms = int((time.time() - start_time) * 1000)
        return ChatResponse(
            answer=cached.get("answer", ""),
            sources=[
                SourceChunk(
                    id=str(s.get("id", "")),
                    content=s.get("content", ""),
                    category=s.get("category", ""),
                )
                for s in cached.get("sources", [])
            ],
            category=cached.get("category"),
            llm_provider=cached.get("llm_provider", "cache"),
            guardrail_passed=cached.get("guardrail_passed", False),
            cached=True,
            latency_ms=latency_ms,
        )

    # Step 2: Run RAG pipeline
    from scripts.rag import rag_answer
    result = rag_answer(request.question)
    latency_ms = int((time.time() - start_time) * 1000)

    # Step 3: Cache the result (only if guardrail passed)
    if result.get("guardrail_passed"):
        cache_set(request.question, result)

    # Step 4: Log to Supabase (fire-and-forget, never block response)
    try:
        from scripts.chat_logger import log_chat
        log_chat(
            session_id=session_id,
            question=request.question,
            answer=result.get("answer", ""),
            latency_ms=latency_ms,
            language=result.get("language", "en"),
        )
    except Exception:
        pass  # Logging should never crash the app

    # Step 5: Convert source chunks to SourceChunk models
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
        cached=False,
        latency_ms=latency_ms,
    )
