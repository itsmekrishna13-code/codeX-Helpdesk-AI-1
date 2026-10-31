"""codeX Helpdesk Chatbot — FastAPI main app."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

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


@app.get("/api/v1/health")
async def health() -> dict:
    """Status: server + (P3 me) Supabase + LLM checks."""
    checks: dict = {"server": "ok"}
    # P3 me yahan Supabase ping + LLM ping add hoga
    return {"status": "ok", "checks": checks}
