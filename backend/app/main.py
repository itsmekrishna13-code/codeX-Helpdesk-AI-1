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

def _has_question_words(text: str) -> bool:
    """Check if the text contains question words indicating it is not a pure greeting."""
    import re
    question_words = {"what", "how", "why", "when", "where", "which", "who", "whom"}
    normalized = text.lower()
    normalized = re.sub(r"[^\w\s\u0900-\u097F]", " ", normalized)
    tokens = normalized.split()
    for token in tokens:
        clean = token.strip(".,;:!?'\"")
        if clean.lower() in question_words:
            return True
    return False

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
    title: str = ""
    link: str | None = None
    last_updated: str | None = None


class ChatResponse(BaseModel):
    """Chat response sent back to frontend."""
    answer: str
    sources: list[SourceChunk]
    category: str | None
    llm_provider: str
    guardrail_passed: bool
    cached: bool = False
    latency_ms: int = 0
    language: str = "en"
    confidence: float = 0.0
    follow_ups: list[str] = Field(default_factory=list)
    chat_log_id: str | None = None


class ErrorResponse(BaseModel):
    """Clean error response — raw errors kabhi nahi."""
    error: str
    detail: str = ""
    request_id: str = ""


# ---------- Global error handlers ----------

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Clean HTTP error responses."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": "request_failed",
            "detail": str(exc.detail),
            "request_id": getattr(request.state, "request_id", ""),
        },
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Catch-all: never expose raw errors to the client."""
    return JSONResponse(
        status_code=500,
        content={
            "error": "internal_server_error",
            "detail": "Something went wrong. Please try again.",
            "request_id": getattr(request.state, "request_id", ""),
        },
    )


# ---------- Middleware: request id + rate limiting ----------

def _client_ip(request: Request) -> str:
    """Real client IP behind Render/Vercel proxies.

    Render terminates TLS at its proxy, so ``request.client.host`` is often the
    proxy address and every student would share one rate-limit bucket. The
    left-most X-Forwarded-For entry is the originating client.
    """
    forwarded = request.headers.get("x-forwarded-for", "")
    if forwarded:
        first = forwarded.split(",")[0].strip()
        if first:
            return first
    real_ip = request.headers.get("x-real-ip", "").strip()
    if real_ip:
        return real_ip
    return request.client.host if request.client else "unknown"


@app.middleware("http")
async def request_context_middleware(request: Request, call_next):
    """Attach a request id and apply rate limiting to the chat endpoint."""
    request.state.request_id = uuid.uuid4().hex[:12]

    if request.url.path in ("/api/v1/chat", "/api/v1/chat/stream"):
        allowed, retry_after = rate_limiter.is_allowed(_client_ip(request))
        if not allowed:
            return JSONResponse(
                status_code=429,
                content={
                    "error": "rate_limit_exceeded",
                    "detail": f"Too many requests. Try again in {retry_after} seconds.",
                    "request_id": request.state.request_id,
                },
                headers={"Retry-After": str(retry_after)},
            )

    response = await call_next(request)
    response.headers["X-Request-ID"] = request.state.request_id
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


@app.get("/health")
async def health_alias() -> dict:
    """Root-level alias used by uptime pingers and the cold-start banner."""
    return await health()


@app.get("/version")
async def version() -> dict:
    """Build info — no secrets, safe to expose."""
    return {
        "version": app.version,
        "commit": os.environ.get("RENDER_GIT_COMMIT")
        or os.environ.get("GIT_COMMIT")
        or "unknown",
        "environment": settings.environment,
    }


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
    ui_language = (request.language or "auto").strip().lower()

    # Greeting fast-path: pure greetings answered instantly, no retrieval / LLM.
    from scripts.greeting import detect_language, is_greeting, get_greeting_reply

    lang = detect_language(request.question, ui_language)
    # Pure greeting — no question content — answer instantly.
    # If the user combined a greeting with a question (e.g. "hi what are the fees"),
    # the greeting fast-path is skipped and the question goes to the RAG pipeline.
    if is_greeting(request.question, lang) and not _has_question_words(request.question):
        latency_ms = int((time.time() - start_time) * 1000)
        return ChatResponse(
            answer=get_greeting_reply(lang),
            sources=[],
            category="greeting",
            llm_provider="greeting",
            guardrail_passed=True,
            cached=False,
            latency_ms=latency_ms,
            language=lang,
            confidence=1.0,
        )

    # Smalltalk fast-path: thanks / bye / identity / help — no retrieval, no LLM.
    from scripts.rag import resolve_reply_language
    from scripts.smalltalk import detect_smalltalk, get_smalltalk_reply

    reply_language = resolve_reply_language(request.question, ui_language)
    smalltalk_kind = detect_smalltalk(request.question)
    if smalltalk_kind:
        latency_ms = int((time.time() - start_time) * 1000)
        return ChatResponse(
            answer=get_smalltalk_reply(smalltalk_kind, reply_language),
            sources=[],
            category="smalltalk",
            llm_provider="smalltalk",
            guardrail_passed=True,
            cached=False,
            latency_ms=latency_ms,
            language=reply_language,
            confidence=1.0,
        )

    # Step 1: Check cache first (skip LLM for repeated questions)
    from scripts.cache import cache_get, cache_set
    cached = cache_get(request.question, ui_language)
    if cached is not None:
        latency_ms = int((time.time() - start_time) * 1000)
        return ChatResponse(
            answer=cached.get("answer", ""),
            sources=[
                SourceChunk(
                    id=str(s.get("id", "")),
                    content=s.get("content", ""),
                    category=s.get("category", ""),
                    title=s.get("title", ""),
                    link=s.get("link"),
                    last_updated=s.get("last_updated"),
                )
                for s in cached.get("sources", [])
            ],
            category=cached.get("category"),
            llm_provider=cached.get("llm_provider", "cache"),
            guardrail_passed=cached.get("guardrail_passed", False),
            cached=True,
            latency_ms=latency_ms,
            language=cached.get("language", reply_language),
            confidence=cached.get("confidence", 0.0),
            follow_ups=cached.get("follow_ups", []),
            chat_log_id=cached.get("chat_log_id"),
        )

    # Step 2: Run RAG pipeline
    from scripts.rag import rag_answer
    result = rag_answer(request.question, ui_language=ui_language)
    latency_ms = int((time.time() - start_time) * 1000)

    # Step 3: Log to Supabase (best effort, never blocks the answer)
    chat_log_id: str | None = None
    try:
        from scripts.chat_logger import log_chat
        chat_log_id = log_chat(
            session_id=session_id,
            question=request.question,
            answer=result.get("answer", ""),
            latency_ms=latency_ms,
            language=result.get("language", "en"),
            confidence=result.get("confidence"),
        )
    except Exception:
        chat_log_id = None  # Logging should never crash the app

    # The log id must reach the client as a string (feedback uses it verbatim).
    if chat_log_id is not None and not isinstance(chat_log_id, str):
        chat_log_id = str(chat_log_id)

    # Step 4: Cache the result (only if guardrail passed). The log id is not
    # cached: each request links feedback to its own row.
    if result.get("guardrail_passed"):
        cache_set(request.question, result, ui_language)

    # Step 5: Convert source chunks to SourceChunk models
    sources = [
        SourceChunk(
            id=str(s.get("id", "")),
            content=s.get("content", ""),
            category=s.get("category", ""),
            title=s.get("title", ""),
            link=s.get("link"),
            last_updated=s.get("last_updated"),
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
        language=result.get("language", reply_language),
        confidence=result.get("confidence", 0.0),
        follow_ups=result.get("follow_ups", []),
        chat_log_id=chat_log_id,
    )
