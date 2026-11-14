# codeX Helpdesk AI — Sample University Chatbot

**Live demo**: `https://sample-university.vercel.app` (frontend) | `https://codex-helpdesk-api.onrender.com` (backend)

A college helpdesk chatbot that answers student questions in English, Hindi, and Marathi about admissions, fees, courses, exams, events, and more — with source citations and honest fallback when data is missing.

---

## Table of Contents

1. [Problem & Solution](#problem--solution)
2. [Features](#features)
3. [Demo Questions](#demo-questions)
4. [Tech Stack](#tech-stack)
5. [How Answers Stay Trustworthy](#how-answers-stay-trustworthy)
6. [Project Structure](#project-structure)
7. [Getting Started](#getting-started)
8. [Configuration](#configuration)
9. [Updating the Knowledge Base](#updating-the-knowledge-base)
10. [Testing and Evaluation](#testing-and-evaluation)
11. [Deployment](#deployment)
12. [API Reference](#api-reference)
13. [Troubleshooting](#troubleshooting)
14. [Known Limitations & Roadmap](#known-limitations--roadmap)
15. [Contributing](#contributing)
16. [Security](#security)
17. [License](#license)
18. [Credits](#credits)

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
- **No guessing**: if the information is not in the knowledge base, the bot says "I don't have that information"
- **Out‑of‑scope refusal**: queries about topics not in the knowledge base (e.g., "Who will win the election?") → polite refusal + helpdesk contact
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
├── dev-files/scripts/    # one‑off helpers (moved from root: add_helper.py, add_upcoming_events.py, fix_greeting.py)
├── tests/            # 205 pytest tests (greeting, smalltalk, guardrails, RAG routing, anonymity)
├── docs/             # AUDIT_FINAL_REPORT.md, MANUAL_CHECKS.md, loop_log.md, audit_bank.py
├── .env.example      # placeholder env vars (NEVER commit .env)
├── .gitignore        # covers .env, .env.local, logs, node_modules, __pycache__, venv, .pytest_cache
├── README.md         # ← this file
└── package.json      # Node deps (Next.js 16, React 19)
```

---

## Team Members
Krishna Singh, Jeet Lokhande, Pranav Chavan, Pranav Wable
