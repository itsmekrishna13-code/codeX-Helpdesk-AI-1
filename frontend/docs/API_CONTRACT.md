# codeX API Contract v1 (team ke liye)

Base URL: dev me `http://localhost:8000` · prod me Render URL
Docs: `/docs` (Swagger) — POSTman imports bhi ho jayega

## POST /api/v1/chat
**Request**
```json
{ "message": "SY ke fees kitni hai?", "language": "auto", "session_id": "uuid" }
```
`language`: "auto" | "en" | "hi" | "mr" (auto = backend detect karega)

**Response 200**
```json
{
  "answer": "...(markdown, tables allowed)...",
  "sources": [{ "title": "Fees Structure PDF", "category": "fees", "last_updated": "2026-08-12" }],
  "language": "hi",
  "confidence": 0.87,
  "session_id": "uuid"
}
```

**Guardrail case (data nahi mila) → HTTP 200 hi, answer me fallback:**
```json
{
  "answer": "Ye info mere paas nahi hai. Helpdesk se contact karo: hello@example.edu",
  "sources": [],
  "language": "en", "confidence": 0.0, "session_id": "uuid"
}
```

## Errors (sab endpoints)
| Code | Kab |
|---|---|
| 400 | input khali / >500 chars |
| 404 | unknown route |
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
| `GET  /api/v1/health` | ✅ live |

## Frontend note (Pranav B/C)
- `lib/mockApi.ts` ye contract use karo, main kal tak real API ready karunga P0-P2
- CORS: dev pe `http://localhost:3000` already allowed
