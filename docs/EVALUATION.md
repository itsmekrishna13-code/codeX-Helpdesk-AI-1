# Evaluation

Evaluation set: `evals/questions.jsonl` — 40 questions across English (14),
Hindi (8), Marathi (6), Hinglish (6) and 6 out-of-scope / personal-record
questions.

Runner: `scripts/evaluate.py` (local in-process or remote HTTP mode).

Metrics (latest clean local run):

| Metric | Result |
|---|---|
| Total questions | 40 |
| Category routing | 34 / 34 |
| Unknown / personal-record handled | 6 / 6 |
| Errors | 0 |
| Median latency | ~1 s |

Per-question answers, sources and latency are stored in
`evals/results_local.json`. Answer correctness is reviewed manually against
those records; the runner's automated `grounded` flag is conservative (an
explicit "I don't know" is not counted as grounded even when appropriate).

## Known limitations

- Retrieval is lexical; pgvector query embedding is deferred.
- Groq free tier (8000 TPM) causes occasional 429s, handled by the
  Groq-secondary -> Gemini fallback chain.
- Notices table is empty; `/api/v1/notices` returns an empty list safely.
- `/api/v1/admin/reindex` reports `not_configured` until a runtime embedding
  worker exists.
- Gemini fallback quota is exhausted in the current deployment.
