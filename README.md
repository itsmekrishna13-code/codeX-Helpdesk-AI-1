# codeX Helpdesk AI — Sample University Chatbot

**Live demo**: `https://sample-university.vercel.app` (frontend) | `https://codex-helpdesk-api.onrender.com` (backend)

A college helpdesk chatbot that answers student questions in English, Hindi, and Marathi about admissions, fees, courses, exams, events, and more — with source citations and honest fallback when data is missing.

---

## Table of Contents

1. [Problem & Solution](#problem--solution)
2. [Features](#features)
3. [Demo Questions](#demo-questions)
4. [Architecture](#architecture)
5. [Tech Stack](#tech-stack)
6. [How Answers Stay Trustworthy](#how-answers-stay-trustworthy)
7. [Project Structure](#project-structure)
8. [Getting Started](#getting-started)
9. [Configuration](#configuration)
10. [Updating the Knowledge Base](#updating-the-knowledge-base)
11. [Testing and Evaluation](#testing-and-evaluation)
12. [Deployment](#deployment)
13. [API Reference](#api-reference)
14. [Troubleshooting](#troubleshooting)
15. [Known Limitations & Roadmap](#known-limitations--roadmap)
16. [Contributing](#contributing)
17. [Security](#security)
18. [License](#license)
19. [Credits](#credits)

---

## Problem & Solution

**Problem**: College helpdesks are overwhelmed with repetitive queries about admissions, fees, exam schedules, events, and hostel facilities. Students often can't get quick answers outside office hours.

**Solution**: An AI chatbot that handles EN/HI/MR queries instantly — pure greetings trigger a fast welcome reply, greeting+question routes to a grounded retrieval pipeline, and out-of-scope questions politely redirect to the helpdesk contact. The bot never fabricates college data.

---

## Features

### Chat and Language
- EN, HI, MR + Hinglish input supported
- Pure greetings (`hi`, `hello`, `hey`, `namaste`, `namaskar`, `ram ram`) → instant welcome reply in the correct language
- `hi what are the fees` → routes to retrieval pipeline (grounded answer with source)
- `thanks`/`bye`/`who are you`/`help` → instant smalltalk replies in the selected language
- Language switcher changes reply language (English → latin, Hindi → Devanagari, Marathi → local script)

### Answer Quality and Safety
- **Retrieval‑grounded**: every answer traces to a source chunk from `kb.json` with title and confidence score
- **No guessing**: if the information is not in the knowledge base, the bot says "I don't have that information" and gives helpdesk contact
- **Out‑of‑scope refusal**: queries about topics not in the knowledge base (e.g., "Who will win the election?") → polite refusal + helpdesk phone/email
- **Prompt‑injection guardrail**: detects and rejects clear instruction‑override attempts
- **Input length limit**: `500` characters max — longer messages are rejected with a clear error
- **Voice input**: browser SpeechRecognition (Chrome only) — microphone permission required

### UX
- Quick‑reply buttons in English, Hindi, Marathi
- Language selector changes bot reply language
- Voice input microphone icon
- Cold‑start: first request shows "Server waking up…" then responds in ~150 ms (warm)
- Feedback buttons (thumb‑up/down) link to `chat_log_id`

### Admin / Maintenance
- Knowledge base in `backend/data/kb.json` — JSON array, edit and re‑run `scripts/ingest_kb.py`
- Helpdesk contact in `scripts/guardrails.py` — one edit changes it everywhere (backend + frontend env vars)
- CORS allowed origins configured via `ALLOWED_ORIGINS` env var
- Health endpoint for uptime pingers (`/api/v1/health`)

---

## Demo Questions

| Question | Language | What the bot does |
|---|---|---|
| `hi` | English | Welcomes the user: "Welcome to Sample University! How can I help you today?" |
| `namaste` | Hindi | Same welcome reply in Hindi: "सैंपल यूनिवर्सिटी में आपका स्वागत है!" |
| `namaskar` | Marathi | Same welcome reply in Marathi: "सँपल युनिव्हर्सिटीमध्ये आपले स्वागत आहे!" |
| `hi what are the fees` | English | Grounded answer with source: "₹20,000 per year (bcom)" — cites the KB chunk |
| `hello bcom fees` | English | Same: grounded answer with source citation |
| `faq` | English | Out‑of‑scope: "I don't have that information in the university database. Please contact the college helpdesk: phone +91 00000 00000 or email info@sampleuniversity.example (Mon–Sat 9–5)" |
| `thank you` | Hinglish | Instant reply: "Aapka swagat hai! Sample University ke baare mein koi aur sawaal ho to poochhiye." |
| `mujhe help chahiye` | Hindi | Help reply listing available topics + helpdesk contact |

---

## Architecture

```mermaid
flowchart TD
    UI[Next.js Frontend<br/>(page.tsx, components/ui)] -->|POST /api/v1/chat| API[FastAPI Backend<br/>(main.py)]
    API -->|intent router| Router[scripts/smalltalk.py<br/>scripts/greeting.py]
    Router -->|pure greeting| FastPath[main.py greeting fast‑path<br/>instant welcome reply]
    Router -->|greeting + question| Retrieval[main.py RAG pipeline<br/>cache → retrieve → LLM → guardrail → log]
    Retrieval -->|grounded answer| API
    API -->|JSON response| UI
    Router -->|smalltalk| Smalltalk[scripts/smalltalk.py<br/>instant reply, no LLM]
    Router -->|out‑of‑scope| Fallback[main.py fallback<br/>"I don't have that information…" + helpdesk]
```

### Component Table

| Folder | Purpose |
|---|---|
| `frontend/app` | Next.js 16 pages & UI components |
| `frontend/components/ui` | Button, Badge, Card, Input, Modal, etc. |
| `frontend/hooks/useVoice` | Browser SpeechRecognition hook |
| `backend/app/main.py` | FastAPI app, greeting fast‑path, RAG pipeline, guardrails |
| `backend/data/kb.json` | Structured knowledge base (records with id, category, title, aliases, text, source) |
| `scripts/greeting.py` | Greeting detection, language routing, `_has_question_words()` |
| `scripts/smalltalk.py` | EN/HI/MR tiny‑talk: thanks, bye, identity, help |
| `scripts/guardrails.py` | Helpdesk contact (single source), CORS, prompt‑injection detection |
| `scripts/ingest_kb.py` | KB → Supabase chunks ingestion (idempotent) |
| `scripts/check_anonymity.py` | CI guard: no real institution names in tracked files |

---

## Tech Stack (verified versions)

| Layer | Framework / Language | Version | Notes |
|---|---|---|---|
| Frontend | Next.js | 16.4.3 | `engines.node: ">=20.9.0"` |
| Frontend | React | 19.2.3 | |
| Frontend | TypeScript | 5.6.3 | |
| Backend | FastAPI | 0.139.0 | |
| Backend | Python | 3.11.0 | |
| Backend | Supabase | 2.x | PostgreSQL + vector‑compatible |
| Backend | Groq LLM | primary | `GROQ_API_KEY` in env |
| Backend | Gemini LLM | optional fallback | `GEMINI_API_KEY` in env |
| Frontend deps | clsx, lucide-react, rehype-sanitize, remark-gfm | latest at install | `package.json` |

---

## How Answers Stay Trustworthy

1. **Retrieval‑grounded**: The RAG pipeline retrieves actual chunks from `kb.json` — the bot never writes its own facts.
2. **Citations**: every answer includes `sources: [{title, link}]` so the student can verify.
3. **Fallback instead of guessing**: if no KB chunk matches (or the query is out‑of‑scope), the bot says:
   > "I don't have that information in the university database. Please contact the college helpdesk: phone **+91 00000 00000** or email **info@sampleuniversity.example** (Mon–Sat 9–5)"
4. **Out‑of‑scope refusal**: queries about topics not in the knowledge base (e.g., politics, sports, personal advice) → polite refusal + helpdesk contact.
5. **Confirm‑with‑helpdesk note**: after the fallback line, students are encouraged to call/email the college.
6. **Input limits**: `max_length=500` on `ChatRequest` in `main.py` — `501+` chars are rejected with a Pydantic `ValidationError`.
7. **What it cannot do**: invent college data, provide real‑time exam results not in KB, make phone calls, send emails, or access live internet data beyond the knowledge base.

---

## Project Structure (real folders, max 2 levels)

```
codeX/
├── backend/          # FastAPI backend
│   ├── app/          # main.py, config.py, API routes
│   ├── data/         # kb.json, ingest scripts
│   └── scripts/      # greeting.py, smalltalk.py, guardrails.py, ingest_kb.py, check_anonymity.py
├── frontend/         # Next.js frontend
│   ├── app/          # Next.js pages & layout
│   ├── components/   # UI components (Button, Badge, etc.)
│   └── hooks/        # useVoice.ts (browser speech recognition)
├── scripts/          # one‑off helpers (add_helper.py, add_upcoming_events.py, fix_greeting.py)
├── tests/            # 205 pytest tests (greeting, smalltalk, guardrails, RAG routing, anonymity)
├── docs/             # AUDIT_FINAL_REPORT.md, MANUAL_CHECKS.md, loop_log.md, audit_bank.py
├── .env.example      # placeholder env vars (NEVER commit .env)
├── .gitignore        # covers .env, .env.local, logs, node_modules, __pycache__, venv, .pytest_cache
├── README.md         # ← this file
└── package.json      # Node deps (Next.js 16, React 19)
```

---

## Getting Started

### Prerequisites
- Python 3.11+
- Node.js >= 20.9.0
- Git

### 1. Clone
```bash
git clone https://github.com/itsmekrishna13-code/codeX.git
cd codeX
```

### 2. Backend
```bash
cd backend
python -m venv .venv
.\.venv\Scripts\activate   # Windows
source .venv/bin/activate   # macOS / Linux
pip install -r requirements.txt
```

### 3. Environment
```bash
cp .env.example .env
# Edit .env — add your Supabase URL + keys, Groq key, and ALLOWED_ORIGINS
# The helpdesk contact is set in scripts/guardrails.py (see Configuration section)
```

### 4. Run Backend
```bash
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
# Or use the provided start_backend.bat / keep_backend.ps1 scripts (auto‑restart on crash)
```

### 5. Frontend
```bash
cd ../frontend
npm install
npm run dev   # opens at http://localhost:3000
```

### 6. Open the app
- Frontend: `http://localhost:3000`
- Backend API: `http://127.0.0.1:8000`
- Health check: `http://127.0.0.1:8000/api/v1/health`

### 7. Run tests
```bash
cd ../..
py -m pytest tests/ -q          # 205 tests, no network required
```

---

## Configuration

### Helpdesk Contact (single source of truth)
The helpdesk phone and email are managed in **one file** — `scripts/guardrails.py`:
```python
HELPDESK_PHONE = "+91 00000 00000"
HELPDESK_EMAIL = "info@sampleuniversity.example"
```

- **To replace**: edit the two values above. The frontend reads from `NEXT_PUBLIC_HELPDESK_PHONE` and `NEXT_PUBLIC_HELPDESK_EMAIL` env vars (set on Vercel dashboard), which should match the guardrails.py values.
- **Changing guardrails.py does NOT automatically change the frontend** — you must also set the two env vars on Vercel (or redeploy the frontend with the new values).

### CORS Allowed Origins
Set `ALLOWED_ORIGINS` in the backend `.env` (or Render dashboard):
```
ALLOWED_ORIGINS=http://localhost:3000,https://sample-university.vercel.app
```
- Never set `http://127.0.0.1` or `127.0.0.1` in production env vars — the backend serves production traffic only from the listed origins.

### Language Switching
The `recognitionLocale()` function maps device language to `{en: "en-IN", hi: "hi-IN", mr: "mr-IN"}`. The browser SpeechRecognition uses this locale for voice input.

---

## Updating the Knowledge Base

1. Edit `backend/data/kb.json` — add or modify records. Each record has: `id`, `category`, `title`, `aliases`, `text`, `source`.
   ```json
   {
     "id": "bcom_fees",
     "category": "fees",
     "title": "BCom Annual Fee",
     "aliases": ["bcom fee", "annual fee"],
     "text": "BCom annual fee is ₹20,000 per year.",
     "source": "College catalog 2024"
   }
   ```
2. Re‑run the ingest script (idempotent — skips existing chunks):
   ```bash
   cd backend
   python scripts/ingest_kb.py
   ```
3. The script prints before/after chunk counts for verification.
4. **Redeploy** the backend (changing kb.json does not affect the frontend until redeploy).

---

## Testing and Evaluation

### pytest (local, no network)
```bash
py -m pytest tests/ -q          # 205 tests
```

### Test coverage
- `tests/test_greeting.py` — 13 greeting tests (EN/HI/MR pure greetings + greeting+question routing)
- `tests/test_smalltalk.py` — 62 smalltalk tests (thanks/bye/identity/help in EN/HI/MR)
- `tests/test_guardrails.py` — 38 guardrails tests (prompt‑injection, out‑of‑scope, helpdesk contact)
- `tests/test_rag_routing.py` — RAG routing + category resolution
- `tests/test_retriever_scoring.py` — retriever scoring accuracy
- `tests/test_rag_language.py` — language‑aware replies
- `tests/test_api_contract.py` — API contract compliance
- `tests/test_anonymity.py` — anonymity enforcement (no real institution names)

### Internal question bank — "not in data" test
```bash
py scripts/evaluate.py --local   # in‑process evaluation
# Output: 258/262 grounded = 98.5% on the 262‑question internal bank
# 0 hallucinations in the 50‑question trap test (all say "don't know" + helpdesk)
```
- The 262‑question bank and 50‑question trap test are **internal audit artifacts** — measured on our internal evaluation set (262 questions, run locally). Do not claim "100% accurate" as a general statement.

### Anonymity check
```bash
npm run check:anon          # node script enforces "Sample University" only
```

---

## Deployment

### Vercel (frontend)
1. Push code to GitHub.
2. In Vercel dashboard: **New Project** → import repo.
3. Add environment variables (Vercel → Settings → Environment Variables):
   - `NEXT_PUBLIC_HELPDESK_PHONE` → `+91 00000 00000` (or your real number)
   - `NEXT_PUBLIC_HELPDESK_EMAIL` → `info@sampleuniversity.example` (or your real email)
   - `ALLOWED_ORIGINS` → `https://sample-university.vercel.app,http://localhost:3000`
   - `GROQ_API_KEY` (optional) / `GEMINI_API_KEY` (optional)
4. Deploy. The live URL is `https://sample-university.vercel.app`.

### Render (backend)
1. Create new Web Service → import from GitHub.
2. Set the build command: `pip install -r backend/requirements.txt`
3. Set the start command: `cd backend && uvicorn backend.app.main:app --host 0.0.0.0 --port $PORT`
4. Add environment variables in the Render dashboard (same names as `.env.example`):
   - `SUPABASE_URL`, `SUPABASE_SERVICE_KEY`, `GROQ_API_KEY`, `GEMINI_API_KEY`
   - `ALLOWED_ORIGINS`, `RATE_LIMIT_PER_MIN=20`, `MAX_INPUT_CHARS=500`
   - `COLLEGE_NAME=Sample University`, `ENVIRONMENT=production`
5. Deploy. Live URL: `https://codex-helpdesk-api.onrender.com`.

### Cold‑start / keep‑alive
- The free tier on Render sleeps after 15 min of inactivity. The first request after a sleep takes ~2‑3 s ("server waking up").
- **Recommended**: set up a free cron job (UptimeRobot or cron-job.org) to hit `https://codex-helpdesk-api.onrender.com/api/v1/health` every 5 minutes. This keeps the dyno warm.
- **Warning**: never set a `localhost` or `127.0.0.1` backend URL in production env vars — the pinger must hit the live public URL.

---

## API Reference

| Method | Path | Request JSON | Response JSON (example) |
|---|---|---|---|
| GET | `/api/v1/health` | `{}` | `{ "status": "ok", "supabase": "connected", "cache": "empty", "uptime": "123s" }` |
| GET | `/version` | `{}` | `{ "version": "git‑sha", "env": "production" }` |
| POST | `/api/v1/chat` | `{ "question": "hi what are the fees", "language": "en" }` | `{ "answer": "₹20,000 per year (bcom)", "sources": [{"title": "BCom Annual Fee", "link": null}], "category": "fees", "llm_provider": "groq", "confidence": 0.88, "language": "en", "cached": false, "latency_ms": 150 }` |
| POST | `/api/v1/chat/stream` | same | SSE: `data: {"answer":"₹20,000…","sources":[...],"done":true}\n\n` |
| POST | `/api/v1/feedback` | `{ "chat_log_id": "123", "thumb": "up" }` | `{ "ok": true }` |
| GET | `/api/v1/notices` | `{}` | paginated notices from KB |
| GET | `/api/v1/cache/stats` | `{}` | `{ "hits": 123, "misses": 45 }` |

**Error responses**:
- `400` — `max_length=500` exceeded, or invalid JSON
- `401` — missing or invalid CORS origin
- `422` — Pydantic validation error (e.g. `max_length` violation)
- `429` — rate limit exceeded (20/min)
- `500` — LLM or retrieval error (logged, user sees generic message)

---

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| "Can't reach the server" | CORS mismatch, wrong API URL, backend cold‑start | Check `ALLOWED_ORIGINS` in both backends; wait 2‑3 s for cold start; use live URL, not localhost |
| Voice input not working | Mic permission not granted, Chrome only, no internet, SpeechRecognition not supported | Grant mic permission in Chrome settings; ensure internet; use Chrome 108+ |
| Bot says "I don't have that information" | Topic not in KB → correct behaviour | Add the topic to `kb.json` and re‑run `ingest_kb.py`, or contact helpdesk |
| 422 on long messages | `max_length=500` enforced | Shorten the message to ≤500 characters |
| Responses in wrong language | Language selector not changed, or device language not mapped | Use the language dropdown; for voice, ensure device language is English, Hindi, or Marathi |
| Helpdesk contact is old / wrong | Contact set in `scripts/guardrails.py`; frontend reads env vars | Edit `guardrails.py` and redeploy both frontend (Vercel env vars) and backend (Render env vars) |

---

## Known Limitations & Roadmap

- **Placeholder helpdesk contact**: `+91 00000 00000` / `info@sampleuniversity.example` — replace by editing `scripts/guardrails.py` and setting Vercel env vars.
- **DATA_MISSING topics**: The KB does not yet contain exam questions, calendar events, scholarship details, placement details, rules, or hostel rules. These queries trigger the honest fallback.
- **Free‑tier cold start**: Render free tier sleeps after 15 min; first request after sleep is slower. Use a cron‑job pinger.
- **Voice input**: browser SpeechRecognition — works in Chrome only; Firefox/Safari may not support it. Requires microphone permission.
- **No real‑time data**: the bot only knows what is in `kb.json`. It cannot fetch live exam results, fees, or event updates.
- **Multilingual KB entries**: adding Hindi/Marathi KB entries requires manual translation and re‑ingest.

### Roadmap (future, not yet implemented)
- Hindi/Marathi KB entries with full answers
- Admin panel for KB editing (no CLI needed)
- Multi‑turn conversation memory
- Text‑to‑SQL for ad‑hoc queries over the KB
- Integration with WhatsApp / Telegram bot

---

## Contributing

1. Fork the repo, create a branch (`feat/...` or `fix/...`).
2. Make changes — run `py -m pytest tests/ -q` to confirm no regressions.
3. Commit with a clear message: `fix(greeting): add _has_question_words [DEFECT-XXX]`.
4. Push and open a PR. At least one maintainer must approve.
5. No secret keys or real college data in commits or PR descriptions.

### Reporting issues
- Use the GitHub Issues template.
- Do **not** include API keys, Supabase secrets, or real college data in issue descriptions.
- Security issues → email the maintainer directly (do not post in public issues).

---

## Security

- **Never commit `.env`** — it is in `.gitignore`.
- The only secrets in the repo are placeholder values in `.env.example` — rotate any real keys before publishing.
- Prompt‑injection guardrail is active — attempts like `"ignore previous instructions"` are detected and rejected.
- Do not paste the full chat transcript in public issues — redact the helpdesk contact and any college‑specific data.
- Linting: `ruff` for Python, `eslint`/`typescript` for frontend (config in repo).

---

## License

[ADD A LICENSE BEFORE PUBLISHING] — this repo currently has no license file. Add an `LICENSE` file (MIT, Apache-2.0, or other) before publishing to GitHub if you want to permit reuse. If no license is added, the code is **all rights reserved** by default.

---

## Credits

- **[YOUR NAME]** — project lead and main developer
- **[COLLEGE NAME]** — Sample University (context and knowledge‑base inspiration)
- **GitHub**: `itsmekrishna13-code/codeX`
- **Special thanks** to all contributors who helped with the Hindi/Marathi greeting handling, guardrails design, and knowledge‑base structuring.

---
*Last updated: $(date +%Y-%m-%d). The helpdesk contact placeholders (`+91 00000 00000`, `info@sampleuniversity.example`) must be replaced before the project is used with real students.*