# codeX Helpdesk Chatbot — PLAN.md (Krishna's tracker)

> Srujan 2026 · AI-01 · Team codeX · **Round 1 submission: 15 Nov 2026** (judging 15–25 Nov)
> ⚠️ Anonymity: "Birla/BKBCK/Kalyan" kahin nahi — sirf "Sample University" (disqualification risk)

## Goal
RAG chatbot: college data se 3-language jawab (En/Hn/Mr + Hinglish), source ke saath, "pata nahi" guardrail.
**Mera role:** Backend (FastAPI), Supabase, data pipeline, Render deploy, GitHub, API contract.

## Phases
| Phase | Dates | Kaam | Status |
|---|---|---|---|
| P0 Setup | Nov 1–2 | Branches + .gitignore, Supabase + pgvector + schema.sql + RLS, config.py, API contract team ko | 🔶 IN PROGRESS |
| P1 Data pipeline | Nov 3–6 | scrape_web.py, parse_pdfs.py, clean_anonymize.py + test, chunking, seed_db.py | ⬜ |
| P2 Core RAG | Nov 6–9 | retriever (pgvector top 4–5), llm.py (timeout/retry), rag.py + guardrails, POST /chat, lang detect | ⬜ |
| P3 Reliability | Nov 9–11 | error handler, rate limit, CORS, cache, fallback LLM, /health, memory | ⬜ |
| P4 Extras | Nov 11–12 | Stream (SSE), /notices /feedback /analytics, admin upload (agar time) | ⬜ |
| P5 Eval + Deploy | Nov 12–14 | 30–50 eval set + accuracy, Render deploy, keep-alive, README clean | ⬜ |
| P6 Submission | Nov 14–15 | Unstop + official registration, final anonymity check | ⬜ |

**Keys.** Gemini ✅ · Groq ✅ (fallback) · Supabase URL+service_key — .env me
**Endpoints.** /api/v1/chat · /chat/stream · /notices · /feedback · /analytics · /admin/upload · /admin/reindex · /health
**Tables.** documents · chunks (pgvector) · chat_logs · feedback · notices

## Daily log
### 2026-10-31
- **Kiya:** repo clone + git identity fix (itsmekrishna13-code), PLAN.md banaya
- **Kal (Nov 1):** branches (dev), .gitignore + .env.example, config.py, Supabase project + schema.sql, API contract doc team ko
