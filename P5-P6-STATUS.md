# codeX Remaining Phases Report

Updated: 2026-11-05

## Completed

- P0 Setup: complete
- P1 Data pipeline: complete
- P2 Core RAG: complete
- P3 Reliability: complete
- P4 Extras: complete and deployed
- P5 Evaluation and documentation: complete
- P6a Hardening pass: complete and deployed (commit `8d3efce`)

## Remaining phases: 1

### P6 — Submission (REMAINING)

- Final frontend + backend integration check with Pranav.
- Final anonymity check: use `Sample University` in submission-facing material.
- Final demo run and screenshots/video if required.
- Complete Unstop/official registration and submit before the deadline.

## P6a hardening pass (2026-11-05)

What changed on top of `343344b`:

- Instant smalltalk fast path (thanks / bye / identity / help) in EN, HI, MR and
  Hinglish, plus a prompt-injection guard — no retrieval, no LLM call.
- Reply language now follows the UI language (`language` field in the request)
  instead of only detecting it from the question text.
- Every fallback, service-busy and personal-record reply is localized and ends
  with the real helpdesk contact (`+91 00000 00000` / `info@sampleuniversity.example`).
- Fees/dates answers carry a "confirm with the helpdesk" line.
- Chat response adds `language`, `confidence`, `follow_ups`, `chat_log_id` and
  per-source `title` / `link` / `last_updated`; fallback answers cite no sources.
- Category keyword map aligned with the values actually stored in
  `chunks.category` (`courses`, `campus`, `faculty`, `faculty_individual`).
- Proxy-aware rate limiting (`X-Forwarded-For`), `X-Request-ID` on every
  response, `request_id` in error bodies, `/health` alias and `/version`.
- Feedback accepts `chat_log_id` from the client and no longer fails on
  Supabase's empty insert body (verified live: `{"status":"ok","feedback_id":7}`).
- Chat logs are PII-redacted before insert.
- Docs: `docs/API_CONTRACT.md` updated, `docs/DATA_MISSING.md` and
  `docs/OPERATIONS.md` added.

## Live verification summary (2026-11-05)

- `/version`: 200, commit `8d3efcefdb27249eb2f26d778182cba67e2256b1`, production
- `/health`: 200, Supabase OK
- `/api/v1/chat` greeting: 200, `provider=greeting`, 1 ms backend, 124 ms wall
- `/api/v1/chat` smalltalk (Hindi "धन्यवाद"): 200, `provider=smalltalk`, 18 ms backend
- `/api/v1/chat` fees (EN): 200, `groq`, 5 sources, `confidence=0.88`, 2.4 s backend
- `/api/v1/chat` contact query: 200, `category=campus`, 5 sources, `confidence=0.95`
- `/api/v1/chat` unknown question: 200, `guardrail_passed=false`, 0 sources, helpdesk contact in answer
- `/api/v1/feedback` with `chat_log_id`: 200, `{"status":"ok","feedback_id":7}`
- Rate limit: 20× 200 then 429 with `retry-after` and `request_id` (per spoofed IP)
- `/api/v1/notices`: 200, empty data set (`DATA_MISSING`)
- `/api/v1/analytics`: admin protected
- `/api/v1/admin/reindex`: intentionally `not_configured` without runtime embedding worker

## Test status

- `py -m pytest tests -q`: **205 passed** (smalltalk, language honouring,
  fallbacks, citations, contract, feedback both paths, routing, guardrails,
  retriever scoring, greeting, anonymity).
- Frontend `npm run typecheck` and `npm run build`: pass (10 routes).

## Known gaps (data, not code)

Exams, academic calendar, scholarship detail, placement detail, rules,
hostel/library rules, notices feed and programme eligibility are `DATA_MISSING`
— see `docs/DATA_MISSING.md`. Runbook: `docs/OPERATIONS.md`.

## Bottom line

P6a hardening is deployed and verified. Only P6 (submission) remains.
