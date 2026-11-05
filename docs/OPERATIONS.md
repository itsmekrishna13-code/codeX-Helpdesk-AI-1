# OPERATIONS — running and checking the helpdesk bot

Short runbook for whoever runs the demo next. No secrets are written here.

## 1. Start the backend (local)

```powershell
cd "D:\Srujan hackathon\codeX\backend"
py -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

- Use `--host 0.0.0.0` only when another device must reach it.
- If port 8000 is already taken, an old uvicorn is still running. Find it with
  `netstat -ano | Select-String ":8000"` and kill that PID. `Get-NetTCPConnection`
  does not always report the listener on Windows, so verify with `netstat`.
- Config comes from `backend/.env` (`SUPABASE_URL`, `SUPABASE_SERVICE_KEY`,
  `GROQ_API_KEY`, `GEMINI_API_KEY`, `ALLOWED_ORIGINS`, `RATE_LIMIT_PER_MIN`,
  `MAX_INPUT_CHARS`, `COLLEGE_NAME`, `ENVIRONMENT`).

## 2. Start the frontend (local)

```powershell
cd "D:\Srujan hackathon\codeX\frontend"
npm install          # first time only
npm run dev
```

`NEXT_PUBLIC_API_URL` must point at the backend (`http://localhost:8000` by
default). `NEXT_PUBLIC_USE_MOCK=true` serves mock data with no backend.

## 3. Health, version, readiness

| Endpoint | Expected |
|---|---|
| `GET /health` | `{"status":"ok","checks":{"server":"ok","supabase":"ok",...}}` |
| `GET /api/v1/health` | same body (alias) |
| `GET /version` | `{"version":"0.2.0","commit":"<render commit or unknown>","environment":"..."}` |
| `GET /api/v1/cache/stats` | cache hits/misses/size |

A `supabase` check of `"unavailable"` means the KB cannot be read — the bot will
answer every question with the helpdesk fallback. Check `SUPABASE_URL` /
`SUPABASE_SERVICE_KEY` before demoing.

## 4. Cold start (free tier)

Render's free instance sleeps. First request after a sleep can take 30-60 s.
The UI shows a "server waking up" state instead of an error; do not retry-spam.
Before a demo, open `/health` once a minute or two ahead to warm the instance.

## 5. Behaviour contract (what a reviewer will see)

| Input | Behaviour |
|---|---|
| Greeting (`hi`, `नमस्ते`) | Instant, no LLM, always says "Sample University" |
| Thanks / bye / "who are you" / "what can you do" | Instant smalltalk reply, 4 languages (EN/HI/MR/Hinglish) |
| Repeat of an answered question | Served from cache (`cached: true`), 0-3 ms backend |
| Answerable KB question | Grounded answer + up to 5 sources + `confidence` + `follow_ups` |
| Fees / dates / cut-off | Answer plus "confirm with the helpdesk" line |
| Not in the KB / off-topic / personal record / prompt injection | Localized fallback with phone `+91 00000 00000` and email `info@sampleuniversity.example` |
| > `RATE_LIMIT_PER_MIN` requests from one IP | HTTP 429 with `Retry-After` |

`X-Forwarded-For` is honoured so each student behind the Render proxy gets their
own bucket. Only deploy behind a proxy that overwrites the header; otherwise a
client can spoof it.

## 6. Feedback loop

`POST /api/v1/feedback` accepts `{session_id, question, answer, rating,
comment?, chat_log_id?}`. `chat_log_id` comes back in every `/api/v1/chat`
response (except cache hits — the row was already logged, so the session +
question lookup finds it). Rows land in the `feedback` table; `GET /api/v1/analytics`
(admin secret required) aggregates them.

Chat logs are PII-redacted before insert: emails, Indian mobile numbers and
12-digit IDs are masked.

## 7. Tests before any deploy

```powershell
cd "D:\Srujan hackathon\codeX"
py -m pytest tests -q          # 205 tests
cd frontend
npm run typecheck
npm run build
```

## 8. Deploy

Push to the branch Render watches (only after approval). Render rebuilds and
restarts automatically; `/version` then reports the new commit. Keep
`ALLOWED_ORIGINS` in sync with the deployed frontend domain, otherwise the
browser blocks every request with a CORS error.

## 9. Known limits

- KB gaps: see `docs/DATA_MISSING.md` (exams, calendar, scholarships detail,
  placement detail, rules, hostel rules, notices feed).
- `notices` table is empty, so `/notices` renders an empty list.
- Streaming (`/api/v1/chat/stream`) is implemented but the UI flag
  `STREAMING_ENABLED` is `false`.
- Source links are hidden (`SHOW_SOURCE_LINKS = false`) because KB links are
  generic labels, not public URLs.
