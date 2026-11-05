# codeX API Contract v1 (team ke liye)

Base URL: dev me `http://localhost:8000` · prod me Render URL
Docs: `/docs` (Swagger) — POSTman imports bhi ho jayega

## ✅ LIVE ENDPOINTS

### GET /api/v1/health
**Response 200**
```json
{ "status": "ok", "checks": { "server": "ok", "supabase": "ok", "cache": { "hits": 0, "misses": 0, "size": 0, "max_size": 500 } } }
```
`GET /health` is an alias for uptime pingers. `GET /version` returns
`{ "version": "0.2.0", "commit": "<git commit or unknown>", "environment": "..." }`.

### POST /api/v1/chat ✅ LIVE
**Request**
```json
{
  "question": "What are the fees for B.Com?",
  "session_id": "optional-uuid",
  "language": "auto"
}
```
- `question`: min 1 char, max 500 chars (required)
- `session_id`: optional, for tracking
- `language`: `auto` (default), `en`, `hi` or `mr`. An explicit value forces the
  reply language; `auto` detects it from the question (Hinglish included).

**Response 200**
```json
{
  "answer": "The annual fee for the B.Com programme is ₹20,000.\n\nPlease confirm fees and dates with the helpdesk before making a payment.",
  "sources": [
    {
      "id": "1178",
      "content": "[KB: fees_bcom] B.Com annual fee ...",
      "category": "fees",
      "title": "Fees Structure Ocr",
      "link": "college-website",
      "last_updated": "2026-11-04T15:55:51+00:00"
    }
  ],
  "category": "fees",
  "llm_provider": "groq",
  "guardrail_passed": true,
  "cached": false,
  "latency_ms": 1387,
  "language": "en",
  "confidence": 0.88,
  "follow_ups": ["How can I pay the fees?", "Is there a fee refund policy?", "Are there any scholarships?"],
  "chat_log_id": "265"
}
```

**Fields:**
- `answer`: markdown answer (tables allowed)
- `sources`: source chunks used (id, content, category, title, link, last_updated);
  `[]` whenever the answer is a fallback, so unrelated chunks are never cited
- `category`: detected category or null (`greeting` and `smalltalk` for fast paths)
- `llm_provider`: `groq` / `gemini` / `cache` / `greeting` / `smalltalk` / `none`
- `guardrail_passed`: true only for a grounded answer
- `cached`: true when served from the in-process cache
- `language`: language the answer was written in (`en` / `hi` / `mr` / `hinglish`)
- `confidence`: 0..1 explainable score (overlap + number of sources), 0 on fallback
- `follow_ups`: three suggested next questions in the same language
- `chat_log_id`: id of the `chat_logs` row for this answer; `null` on cache hits

**Guardrail case (data nahi mila) → HTTP 200 hi:**
```json
{
  "answer": "I don't have that information in the university database. Please contact the college helpdesk: phone +91 00000 00000 or email info@sampleuniversity.example (Monday to Saturday, 9 AM to 5 PM).",
  "sources": [],
  "category": null,
  "llm_provider": "none",
  "guardrail_passed": false,
  "cached": false,
  "latency_ms": 832,
  "language": "en",
  "confidence": 0.0,
  "follow_ups": ["What is the admission process?", "Where can I see the fee structure?", "Which college events are coming up?"],
  "chat_log_id": "267"
}
```

**Validation error → HTTP 422:**
```json
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": ["body", "question"],
      "msg": "String should have at least 1 character",
      "input": "",
      "ctx": { "min_length": 1 }
    }
  ]
}
```

## Errors (sab endpoints)
| Code | Kab |
|---|---|
| 400 | input khali / >500 chars |
| 404 | unknown route |
| 422 | Pydantic validation error (missing/invalid fields) |
| 429 | rate limit (`RATE_LIMIT_PER_MIN`, default 20 req/min per client IP) |
| 500/503 | server/LLM fail — clean message, raw error KABHI nahi |

Every response carries `X-Request-ID`; error bodies repeat it as `request_id`
so a student can quote it to the helpdesk.

```json
{ "error": "internal_server_error", "detail": "Something went wrong. Please try again.", "request_id": "4f2a9c1b77de" }
```

Rate limiting uses the left-most `X-Forwarded-For` entry (Render proxy), so each
student gets their own bucket. 429 includes `Retry-After` seconds.

## P4 endpoints
| Endpoint | Method | Notes |
|---|---|---|
| `/api/v1/chat/stream` | POST | SSE events: `answer`, `sources`, `done`; accepts same `language` field; `done` carries `language`, `confidence`, `follow_ups`, `category` |
| `/api/v1/notices?category=&page=&limit=` | GET | Paginated; returns empty list if no notices |
| `/api/v1/feedback` | POST | Body: `session_id`, `question`, `answer`, `rating` (`up`/`down`), optional `comment`, optional `chat_log_id`. `chat_log_id` from the chat response links the rating to the exact answer; when omitted the backend looks up the row by session + question |
| `/api/v1/analytics` | GET | Requires `X-Admin-Secret`; returns aggregate counts only |
| `/api/v1/admin/notices` | POST | Requires `X-Admin-Secret`; creates a notice |
| `/api/v1/admin/reindex` | POST | Requires secret; currently returns `not_configured` until runtime embedding worker exists |

Admin endpoints return a safe `status: unavailable` response when `ADMIN_SECRET` is not configured. Notices must be seeded separately before `/notices` returns rows.

## Frontend note (Pranav B/C)
- ✅ `/api/v1/chat` LIVE hai — test karo
- POST body: `{ "question": "user ki question", "session_id": "optional" }`
- Response mein `answer`, `sources`, `category`, `llm_provider`, `guardrail_passed` aayega
- CORS: dev pe `http://localhost:3000` already allowed
