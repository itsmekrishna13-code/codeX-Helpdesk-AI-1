# codeX Helpdesk Chatbot — PLAN.md (Krishna's tracker)

> Srujan 2026 · AI-01 · Team codeX · **Round 1 submission: 15 Nov 2026** (judging 15–25 Nov)
> ⚠️ Anonymity: real institution/city name kahin nahi — sirf "Sample University" (disqualification risk)

## Goal
RAG chatbot: college data se 3-language jawab (En/Hn/Mr + Hinglish), source ke saath, "pata nahi" guardrail.
**Mera role:** Backend (FastAPI), Supabase, data pipeline, Render deploy, GitHub, API contract.

## Phases
| Phase | Dates | Kaam | Status |
|---|---|---|---|
| P0 Setup | Nov 1–2 | Branches + .gitignore, Supabase + pgvector + schema.sql + RLS, config.py, API contract team ko | ✅ DONE |
| P1 Data pipeline | Nov 3–6 | scrape_web.py, parse_pdfs.py, clean_anonymize.py + test, chunking, seed_db.py | ✅ DONE |
| P2 Core RAG | Nov 6–9 | retriever (pgvector top 4–5), llm.py (timeout/retry), rag.py + guardrails, POST /chat, lang detect | ✅ DONE |
| P3 Reliability | Nov 9–11 | error handler, rate limit, CORS, cache, fallback LLM, /health, memory | ✅ DONE |
| P4 Extras | Nov 11–12 | Stream (SSE), /notices /feedback /analytics, admin upload (agar time) | ✅ DONE* |
| P5 Eval + Deploy | Nov 12–14 | 30–50 eval set + accuracy, Render deploy, keep-alive, README clean | ✅ DONE |
| P6 Submission | Nov 14–15 | Unstop + official registration, final anonymity check | ⬜ REMAINING |

**Keys.** Gemini ⚠️ (fallback quota exhausted) · Groq ✅ (primary) · Supabase URL+service_key — deployment env me

`* P4 DONE`: SSE, notices, feedback, and admin-protected analytics routers implemented, deployed, and live-verified. Notices data is currently empty; analytics requires `ADMIN_SECRET`; reindex intentionally reports `not_configured` until a runtime embedding worker exists.
**Endpoints.** /api/v1/chat ✅ · /chat/stream ✅ · /notices ✅ · /feedback ✅ · /analytics ✅ (admin) · /admin/notices ✅ · /admin/reindex ✅ (not_configured) · /health ✅
**Tables.** documents · chunks (pgvector) · chat_logs · feedback · notices
**LLM Models.** Groq: `openai/gpt-oss-120b` · Gemini: `gemini-2.5-flash` (fallback)

## Daily log
### 2026-10-31
- **Kiya:** repo clone + git identity fix, PLAN.md, scaffold (.gitignore/.env.example/backend starter/schema.sql/API contract), Supabase project live (5 tables 200 ✅, RLS), keys configured — **Groq primary, Gemini fallback** (dono tested 200), backend `/health` live :8000, Pranav B/C ko repo invite (user ne bheja)
- **Notes:** schema.sql user ne khud SQL Editor me run kiya ✅ · service_role JWT sahi · push permission rule active
- **Baaki (Nov 1):** college website URL → scrape list, P1 start (scrape_web.py, clean_anonymize.py)

### 2026-11-02 (P5 completion)
- **Kiya:** P5 complete. Created 40-question eval set (en/hi/mr/hinglish + unknown), `scripts/evaluate.py`, pytest suite (67 tests), `scripts/check_anonymity.py`, README, ARCHITECTURE.md, EVALUATION.md, keepalive workflow. Security cleanup: removed hardcoded Supabase key/path from retriever.py and chat_logger.py. Anonymized chunks DB (124 rows). Multilingual category detection + language logging. Groq secondary fallback added. Guardrails extended (off-topic, personal records, provider failure).
- **Baaki (P6):** rotate Supabase key, decide history rewrite, optional ADMIN_SECRET/notices seed/CORS update, final submission.
- **Supabase DB:** Schema created (5 tables + pgvector + match_chunks function) — BUT chunks table has constraints blocking inserts (id GENERATED ALWAYS IDENTITY, embedding NOT NULL, document_id FK). **DB currently empty (0 rows)** — running in Mock Mode.
- **P2 Core RAG:** retriever.py (DB + Mock Mode fallback), llm.py (Groq primary `openai/gpt-oss-120b` + Gemini fallback `gemini-2.5-flash`), guardrails.py (input validation + output safety), rag.py (full pipeline)
- **POST /api/v1/chat LIVE:** FastAPI endpoint working — retrieve → build prompt → LLM → guardrail → return answer + sources. Tested 3 questions (fees/admission/exam) all correct.
- **LLM model updates:** Groq `llama-3.3-70b-versatile` deprecated → switched to `openai/gpt-oss-120b` ✅ · Gemini `gemini-2.0-flash` deprecated → switched to `gemini-2.5-flash` ✅
- **Windows encoding fix:** PYTHONIOENCODING=utf-8 needed for ₹ and special chars
- **Baaki:** DB constraint fix (3 ALTER commands in Supabase SQL Editor) → insert 532 real chunks → P3 (error handler, rate limit, cache)
