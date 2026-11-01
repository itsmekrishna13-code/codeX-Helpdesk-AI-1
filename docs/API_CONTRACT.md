# codeX API Contract v1 (team ke liye)

Base URL: dev me `http://localhost:8000` · prod me Render URL
Docs: `/docs` (Swagger) — POSTman imports bhi ho jayega

## ✅ LIVE ENDPOINTS

### GET /api/v1/health
**Response 200**
```json
{ "status": "ok", "checks": { "server": "ok" } }
```

### POST /api/v1/chat ✅ LIVE
**Request**
```json
{ "question": "What are the fees for B.Com?", "session_id": "optional-uuid" }
```
- `question`: min 1 char, max 500 chars (required)
- `session_id`: optional, for tracking

**Response 200**
```json
{
  "answer": "The fee for the B.Com program is ₹15,000 per year...",
  "sources": [
    {
      "id": "fee_001",
      "content": "B.K. Birla College fees structure: B.Com ₹15,000/year...",
      "category": "fees"
    },
    {
      "id": "fee_002",
      "content": "Additional charges: hostel accommodation ₹8,000/semester...",
      "category": "fees"
    }
  ],
  "category": "fees",
  "llm_provider": "groq",
  "guardrail_passed": true
}
```

**Fields:**
- `answer`: markdown answer (tables allowed)
- `sources`: array of source chunks used (each has id, content, category)
- `category`: detected category (fees/admission/exam) or null
- `llm_provider`: "groq" or "gemini" (which LLM answered)
- `guardrail_passed`: true if answer has sources, false if fallback

**Guardrail case (data nahi mila) → HTTP 200 hi:**
```json
{
  "answer": "I don't have that information in the college database. Please contact the college office.",
  "sources": [],
  "category": "fees",
  "llm_provider": "groq",
  "guardrail_passed": false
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
| 429 | rate limit (20 req/min) |
| 500/503 | server/LLM fail — clean message, raw error KABHI nahi |

## Coming soon (Phase order)
| Endpoint | Phase |
|---|---|
| `POST /api/v1/chat/stream` (SSE) | P4 |
| `GET  /api/v1/notices?category=` | P4 |
| `POST /api/v1/feedback {chat_log_id, rating, comment?}` | P2/P3 ke baad |
| `GET  /api/v1/analytics` (admin) | P4 |
| `POST /api/v1/admin/upload` (admin) | P4 |

## Frontend note (Pranav B/C)
- ✅ `/api/v1/chat` LIVE hai — test karo
- POST body: `{ "question": "user ki question", "session_id": "optional" }`
- Response mein `answer`, `sources`, `category`, `llm_provider`, `guardrail_passed` aayega
- CORS: dev pe `http://localhost:3000` already allowed
