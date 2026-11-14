# 🎓 codeX Helpdesk AI

---

## 📑 Table of Contents

1. [Overview](#-overview)
2. [Features](#-features)
3. [Demo Questions](#-demo-questions)
4. [How It Works](#-how-it-works)
5. [Tech Stack](#-tech-stack)
6. [Project Structure](#-project-structure)
7. [Getting Started](#-getting-started)
8. [Configuration](#-configuration)
9. [Updating the Knowledge Base](#-updating-the-knowledge-base)
10. [Testing & Evaluation](#-testing--evaluation)
11. [Deployment](#-deployment)
12. [API Reference](#-api-reference)
13. [Troubleshooting](#-troubleshooting)
14. [Known Limitations & Roadmap](#-known-limitations--roadmap)
15. [Contributing](#-contributing)
16. [Security](#-security)
17. [License](#-license)
18. [Team](#-team)

---

## 🔎 Overview

🌐 **Live website:** https://sample-university.vercel.app/

**The problem.** College helpdesks are flooded with the same questions — fees, admission documents, exam timetables, events, hostel rules. Students can't get answers outside office hours, staff repeat themselves all day, and Hindi/Marathi-speaking students are often left behind.

**The solution.** codeX Helpdesk AI answers those questions instantly, 24/7, in the student's own language. It uses a **Retrieval-Augmented Generation (RAG)** pipeline: every answer is built from a real record in the college knowledge base, never from the model's imagination. If the knowledge base has no answer, the bot says so and points the student to the helpdesk.

> **Note:** This repository ships with a fictional **"Sample University"** and placeholder contact details so it can be shared publicly. Replace them with your college's data before going live (see [Configuration](#-configuration)).

---

## ✨ Features

### 💬 Chat & Language
- **EN / HI / MR + Hinglish** input supported
- **Instant greetings** — `hi`, `hello`, `hey`, `namaste`, `namaskar`, `ram ram` get a welcome reply in the right language, with no LLM call
- **Greeting + question** (e.g. `hi what are the fees`) is routed to the grounded retrieval pipeline
- **Smalltalk** — `thanks`, `bye`, `who are you`, `help` get instant replies in the selected language
- **Language switcher** — English (Latin), Hindi (Devanagari), Marathi (local script)
- **Voice input** — browser SpeechRecognition (Chrome only, microphone permission required)

### 🛡️ Answer Quality & Safety
- **Retrieval-grounded** — each answer traces to a chunk in `kb.json`, with title and confidence score
- **No guessing** — missing information triggers an honest fallback plus helpdesk contact
- **Out-of-scope refusal** — politics, sports, personal advice, etc. are politely declined
- **Prompt-injection guardrail** — detects and rejects instruction-override attempts
- **Input length limit** — 500 characters max, enforced by Pydantic
- **Rate limiting** — 20 requests/minute by default (configurable)

### 🎨 User Experience
- Quick-reply buttons in English, Hindi and Marathi
- Cold-start notice ("Server waking up…") on free-tier hosting, ~150 ms responses when warm
- 👍 / 👎 feedback linked to a `chat_log_id`

### 🔧 Admin & Maintenance
- Knowledge base lives in a single JSON file (`backend/data/kb.json`)
- Helpdesk contact defined in one place (`scripts/guardrails.py`)
- CORS origins controlled by the `ALLOWED_ORIGINS` env var
- Health endpoint for uptime pingers: `/api/v1/health`

---

## 💡 Demo Questions

| Input | Language | Behaviour |
|---|---|---|
| `hi` | English | Welcome: "Welcome to Sample University! How can I help you today?" |
| `namaste` | Hindi | Welcome reply in Hindi |
| `namaskar` | Marathi | Welcome reply in Marathi |
| `hi what are the fees` | English | Grounded answer with source: "₹20,000 per year (bcom)" |
| `hello bcom fees` | English | Grounded answer with source citation |
| `faq` | English | Fallback: "I don't have that information…" + helpdesk contact |
| `thank you` | Hinglish | Instant smalltalk reply |
| `mujhe help chahiye` | Hindi | Help reply listing available topics + helpdesk contact |

---

## ⚙️ How It Works

```mermaid
flowchart TD
    UI[Next.js Frontend] -->|POST /api/v1/chat| API[FastAPI Backend]
    API --> Router{Intent router<br/>greeting.py + smalltalk.py}
    Router -->|pure greeting| Fast[Instant welcome reply]
    Router -->|smalltalk| Small[Instant reply, no LLM]
    Router -->|out of scope| Fallback[Polite refusal + helpdesk contact]
    Router -->|greeting + question / question| RAG[RAG pipeline]
    RAG --> Cache[Cache check] --> Retrieve[Retrieve KB chunks] --> LLM[LLM: Groq → Gemini fallback] --> Guard[Guardrail check] --> Log[Log + chat_log_id]
    Fast --> UI
    Small --> UI
    Fallback --> UI
    Log -->|answer, sources, confidence| UI
```

### Why answers can be trusted
1. **Retrieval-grounded** — the model answers only from retrieved `kb.json` chunks.
2. **Citations** — every answer includes `sources: [{title, link}]` so students can verify.
3. **Fallback instead of guessing** — no matching chunk means *"I don't have that information in the university database. Please contact the college helpdesk."*
4. **Out-of-scope refusal** — unrelated topics get a polite redirect.
5. **Input limits** — `max_length=500` on `ChatRequest`; longer messages are rejected.

### What it cannot do
Invent college data, give real-time results that aren't in the knowledge base, make calls, send emails, or browse the live internet.

### Knowledge base record format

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

---

## 🧰 Tech Stack

| Layer | Technology | Version | Notes |
|---|---|---|---|
| Frontend | Next.js | 16.4.3 | Node `>=20.9.0` |
| Frontend | React | 19.2.3 | |
| Frontend | TypeScript | 5.6.3 | |
| Frontend | clsx, lucide-react, rehype-sanitize, remark-gfm | latest | UI + safe markdown rendering |
| Backend | FastAPI | 0.139.0 | API + RAG pipeline |
| Backend | Python | 3.11 | |
| Database | Supabase (PostgreSQL) | 2.x | Vector-compatible storage |
| LLM | Groq | primary | `GROQ_API_KEY` |
| LLM | Gemini | optional fallback | `GEMINI_API_KEY` |
| Hosting | Vercel + Render | — | Frontend + backend |

---

## 📁 Project Structure

```
codeX/
├── backend/            # FastAPI backend
│   ├── app/            # main.py, config.py, API routes
│   ├── data/           # kb.json, ingest data
│   └── scripts/        # greeting.py, smalltalk.py, guardrails.py,
│                       # ingest_kb.py, check_anonymity.py
├── frontend/           # Next.js frontend
│   ├── app/            # Pages & layout
│   ├── components/     # UI components
│   └── hooks/          # useVoice.ts (speech recognition)
├── dev-files/scripts/  # One-off helper scripts
├── tests/              # 205 pytest tests
├── docs/               # Audit report, manual checks, audit bank
├── .env.example        # Placeholder env vars (never commit .env)
├── .gitignore
├── package.json
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites
- Python **3.11+**
- Node.js **20.9+**
- A [Supabase](https://supabase.com) project
- A [Groq](https://console.groq.com) API key (Gemini key optional)

### 1. Clone

```bash
git clone https://github.com/itsmekrishna13-code/codeX.git
cd codeX
```

### 2. Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .\.venv\Scripts\activate       # Windows
pip install -r requirements.txt
cp .env.example .env             # then fill in your keys
cd ..
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

### 3. Frontend

```bash
cd frontend
npm install
npm run dev                      # http://localhost:3000
```

### 4. Run the tests

```bash
python -m pytest tests/ -q       # 205 tests, no network required
```

---

## 🔐 Configuration

Copy `.env.example` to `.env` and fill in the values. **Never commit `.env`.**

### Backend (Render)

| Variable | Description |
|---|---|
| `SUPABASE_URL` | Supabase project URL |
| `SUPABASE_SERVICE_KEY` | Supabase service key |
| `GROQ_API_KEY` | Primary LLM key |
| `GEMINI_API_KEY` | Optional fallback LLM key |
| `ALLOWED_ORIGINS` | Comma-separated allowed frontend origins (CORS) |
| `RATE_LIMIT_PER_MIN` | Requests per minute per client (default `20`) |
| `MAX_INPUT_CHARS` | Max message length (default `500`) |
| `COLLEGE_NAME` | College name used in replies |
| `ENVIRONMENT` | `development` / `production` |

### Frontend (Vercel)

| Variable | Description |
|---|---|
| `NEXT_PUBLIC_HELPDESK_PHONE` | Helpdesk phone shown in the UI |
| `NEXT_PUBLIC_HELPDESK_EMAIL` | Helpdesk email shown in the UI |

### Helpdesk contact
Set `HELPDESK_PHONE` and `HELPDESK_EMAIL` in `backend/scripts/guardrails.py`. This is the single source of truth — one edit changes the contact everywhere. Redeploy both frontend and backend afterwards.

---

## 📚 Updating the Knowledge Base

1. Edit `backend/data/kb.json` — add a record with `id`, `category`, `title`, `aliases`, `text`, `source`.
2. Run the ingest script (idempotent — existing chunks are skipped):
   ```bash
   cd backend
   python scripts/ingest_kb.py
   ```
3. Check the printed before/after chunk counts.
4. Push to GitHub to trigger the auto-deploy.

---

## 🧪 Testing & Evaluation

| Check | Result |
|---|---|
| Pytest suite (greeting, smalltalk, guardrails, RAG routing, anonymity) | **205 tests**, run locally with no network |
| Internal question bank | **262 questions — 98.5% grounded** (258/262) |
| Trap test (out-of-scope / unanswerable) | **50 questions — 0 hallucinations**; all answered "don't know" + helpdesk contact |

Extra tooling:
- `ruff` for Python linting, `eslint` + TypeScript for the frontend
- `npm run check:anon` verifies only "Sample University" appears in tracked files

---

## ☁️ Deployment

### Frontend → Vercel
1. Push the repo to GitHub.
2. **New Project** in Vercel → import the repo, set the root to `frontend/`.
3. Add the frontend env vars.

### Backend → Render
1. Create a **Web Service** from the repo.
2. Build command: `pip install -r backend/requirements.txt`
3. Start command: `uvicorn backend.app.main:app --host 0.0.0.0 --port $PORT`
4. Add the backend env vars, including `ALLOWED_ORIGINS` (production URLs only — never `localhost`).

### Avoiding cold starts (Render free tier)
Render free instances sleep after 15 minutes of inactivity; the first request afterwards takes ~2–3 s. Use [UptimeRobot](https://uptimerobot.com) or [cron-job.org](https://cron-job.org) to hit `GET https://<your-backend>/api/v1/health` every 5 minutes.

---

## 📡 API Reference

Base URL: `https://codex-helpdesk-api.onrender.com`

### `POST /api/v1/chat`

**Request**

```json
{
  "message": "What is the BCom fee?",
  "language": "en"
}
```

`message` is limited to 500 characters.

**Response**

```json
{
  "answer": "BCom annual fee is ₹20,000 per year.",
  "sources": [{ "title": "BCom Annual Fee", "link": "College catalog 2024" }],
  "category": "fees",
  "llm_provider": "groq",
  "confidence": 0.92,
  "language": "en",
  "cached": false,
  "latency_ms": 148,
  "chat_log_id": "..."
}
```

*(Values above are illustrative.)*

### `GET /api/v1/health`
Lightweight liveness check for uptime pingers.

### `GET /api/v1/cache/stats`
Cache hit/miss statistics.

### Error codes

| Code | Meaning |
|---|---|
| `400` / `422` | Message too long or invalid — ask the user to shorten it |
| `401` | Missing or invalid CORS origin |
| `429` | Rate limit exceeded (default 20/min) |
| `500` | LLM or retrieval error (logged server-side) |

---

## 🩺 Troubleshooting

| Problem | Fix |
|---|---|
| First request is slow | Render free tier is waking up — set up a health-check pinger |
| CORS / `401` error | Add your frontend URL to `ALLOWED_ORIGINS` and redeploy |
| Bot says "I don't have that information" | The answer isn't in `kb.json` — add it and re-run `ingest_kb.py` |
| Voice input doesn't work | Use Chrome and allow microphone permission |
| `429` errors | Raise `RATE_LIMIT_PER_MIN` or wait a minute |
| Old helpdesk contact still showing | Update `guardrails.py` **and** the Vercel/Render env vars, then redeploy both |

---

## 🗺️ Known Limitations & Roadmap

**Limitations**
- Knowledge is limited to `kb.json` — no live data
- Voice input works in Chrome only
- Hindi/Marathi answers rely on greetings/smalltalk templates and the LLM; full-language KB entries are still being added
- No conversation memory (each message is independent)

**Roadmap**

| Feature | Priority |
|---|---|
| Hindi / Marathi KB entries with full answers | High |
| Admin panel for editing the KB (no CLI) | Medium |
| Text-to-SQL for ad-hoc queries | Medium |
| Multi-turn conversation memory | Low |
| WhatsApp / Telegram integration | Low |
| Custom college branding | Low |
| Usage analytics dashboard | Low |

---

## 🤝 Contributing

1. Fork the repository
2. Create a branch: `git checkout -b feature/your-feature`
3. Make your changes and add tests
4. Run `python -m pytest tests/ -q` and `ruff check .`
5. Commit with a clear message (e.g. `fix(greeting): handle question words`)
6. Open a Pull Request

Please open an issue first for large changes.

---

## 🔒 Security

- `.env` is git-ignored; `.env.example` contains placeholders only
- Prompt-injection guardrail rejects instruction-override attempts
- CORS restricted to `ALLOWED_ORIGINS`
- Input validation (`max_length=500`) and rate limiting (20/min)
- Markdown output sanitized with `rehype-sanitize`
- No real college data or contact details committed to the repo

Found a vulnerability? Please open a private security advisory on GitHub instead of a public issue.

---

## 📄 License

Add a `LICENSE` file before publishing (e.g. MIT) and reference it here.

---

## 👥 Team

| Name |
|---|
| Krishna Singh |
| Jeet Lokhande |
| Pranav Chavan |
| Pranav Wable |

---

<div align="center">

Made with ❤️ for students who just want a quick answer.

</div>
