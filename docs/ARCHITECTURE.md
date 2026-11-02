# Architecture

## Request flow

```
Frontend -> POST /api/v1/chat
  -> rate limit (per IP, 20/min)
  -> cache check (in-memory TTL)
  -> rag_answer(question)
       validate_input (length, injection chars)
       detect_category (multilingual keyword scoring)
       detect_language (en/hi/mr/hinglish)
       is_off_topic / asks_for_personal_record gates
       retrieve()  -- Supabase chunks, lexical ranking
       lexical overlap gate (Latin-script questions)
       build_prompt (chunks capped at 1500 chars)
       call_llm: Groq primary -> Groq secondary -> Gemini
       check_guardrail (no sources / empty / provider failure / dont-know)
  -> cache_set (only if guardrail passed)
  -> log_chat (best-effort)
  -> ChatResponse { answer, sources, category, llm_provider, guardrail_passed, cached, latency_ms }
```

## Data layer

- Supabase (Postgres + pgvector). Tables: `documents`, `chunks`, `chat_logs`,
  `feedback`, `notices`.
- Retrieval is lexical (no runtime embedding worker). `chunks.embedding` exists
  but `match_chunks` is not used at request time.
- 634 chunks across 10 categories.

## Security

- Credentials only from environment. No hardcoded keys or paths.
- `ADMIN_SECRET` gates `/api/v1/analytics`.
- Global exception handler never leaks raw errors.
- Anonymity enforced by `scripts/check_anonymity.py` (CI + pytest).

## Deployment

- Render: `https://codex-helpdesk-api.onrender.com`
- Keep-alive: `.github/workflows/keepalive.yml` pings `/api/v1/health` every
  10 minutes.
