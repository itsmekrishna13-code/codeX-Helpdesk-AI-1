# codeX Helpdesk Chatbot — Backend

FastAPI + Supabase RAG chatbot for a college helpdesk. Answers student
questions in English, Hindi, Marathi and Hinglish, always with the source
chunks it used, and refuses to guess when the information is not in the
knowledge base.

Live API: `https://codex-helpdesk-api.onrender.com`

## Quick start

```bash
# 1. Install dependencies
cd backend
pip install -r requirements.txt

# 2. Configure environment
cp ../.env.example ../.env
# edit .env with your Supabase + Groq (+ optional Gemini) keys

# 3. Run
cd ..
uvicorn backend.app.main:app --host 0.0.0.0 --port 8000
```

## Environment variables

| Variable | Required | Notes |
|---|---|---|
| `SUPABASE_URL` | yes | Supabase project URL |
| `SUPABASE_SERVICE_KEY` | yes | Supabase service-role key |
| `GROQ_API_KEY` | yes | Primary LLM (Groq) |
| `GEMINI_API_KEY` | no | Optional fallback LLM |
| `COLLEGE_NAME` | no | Display name used in prompts. Keep `Sample University` for submissions. |
| `COLLEGE_SOURCE_URL` | no | Base URL used only when re-scraping |
| `ALLOWED_ORIGINS` | no | Comma-separated CORS origins (default `http://localhost:3000`) |
| `ADMIN_SECRET` | no | Required to read `/api/v1/analytics` |
| `ENVIRONMENT` | no | `development` or `production` |

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/v1/health` | Server + Supabase + cache status |
| POST | `/api/v1/chat` | Full RAG answer with sources |
| GET | `/api/v1/notices` | Paginated notices |
| POST | `/api/v1/feedback` | Thumbs up/down on an answer |
| GET | `/api/v1/analytics` | Aggregated stats (admin secret) |
| GET | `/api/v1/cache/stats` | Cache statistics |

## Tests

```bash
py -m pytest          # 67 tests, no network required
py scripts/check_anonymity.py   # submission-safety check
```

## Evaluation

```bash
py scripts/evaluate.py --local                       # in-process
py scripts/evaluate.py --base-url https://codex-helpdesk-api.onrender.com
```

Latest local run (40 questions): category routing 34/34, unknown questions 6/6
handled, 0 errors. See `docs/EVALUATION.md` and `evals/results_local.json`.

## Anonymity

Submission material must use "Sample University". Real institution names must
never appear in tracked files. Enforced by `scripts/check_anonymity.py` (CI +
pytest).
