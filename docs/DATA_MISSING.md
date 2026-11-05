# DATA_MISSING — what the knowledge base still needs

Checklist of student questions the bot currently answers with the "not in the
database, contact the helpdesk" fallback. Everything below is missing **data**,
not missing code: once a row is added to the knowledge base the same pipeline
answers it with no code change.

Verified against `backend/data/kb.json` (88 records, 10 categories) and the live
local API on 2026-11-05.

## Coverage today

| Category | Records | Notes |
|---|---|---|
| `admission` | 4 | process, documents, dates, fee-deadline conflict |
| `campus` | 5 | facilities overview, clubs, helpdesk contact, affiliations, meta |
| `courses` | 17 | UG + PG programme descriptions |
| `events` | 6 | sports meet, cultural fest, science exhibition, placement drive, hackathon, convocation |
| `facilities` | 8 | hostel, transport, library, placement cell, scholarships, canteen, … |
| `faculty` | 8 | department-wise faculty listing |
| `faculty_individual` | 8 | named staff + qualifications |
| `fees` | 7 | per-programme fee structure |
| `notices` | 5 | admission open, fee deadline, exam commencement, result declaration, refund |
| `sports` | 20 | teams and sports facilities |

## Missing (answers fall back to helpdesk contact)

| # | Topic | Example student question | Status | What staff must provide |
|---|---|---|---|---|
| 1 | Exam schedule | "When is the B.Com semester exam?" | `DATA_MISSING` | Per-programme exam timetable + hall-ticket release date |
| 2 | Results / revaluation | "How do I apply for revaluation?" | `DATA_MISSING` | Result publication dates, revaluation window, fee per paper |
| 3 | Academic calendar | "When are the Diwali holidays?" | `DATA_MISSING` | Term dates, holidays, internal-assessment weeks |
| 4 | Scholarships (detail) | "What is the eligibility for the merit scholarship?" | `DATA_MISSING` | Scheme name, eligibility, amount, application window (only a summary sentence exists in `kb_facilities_scholarships`) |
| 5 | Placement cell (detail) | "Which companies recruited last year?" | `DATA_MISSING` | Recruiter list, average package, eligibility criteria (only a summary sentence + one event record exist) |
| 6 | Rules & discipline | "What is the minimum attendance required?" | `DATA_MISSING` | Attendance %, anti-ragging policy, code of conduct, uniform rules |
| 7 | Hostel rules | "What is the hostel in-time?" | `DATA_MISSING` | In-time, visitor policy, mess timings, leave procedure |
| 8 | Library rules (detail) | "How many books can I borrow?" | `DATA_MISSING` | Borrow limit, fine per day, membership rules (timings exist in `kb_facilities_library`) |
| 9 | Notices feed | "Show me the latest notices" | `DATA_MISSING` | `GET /api/v1/notices` returns `{"notices": [], "total": 0}` — the `notices` table has no rows, so the `/notices` page is empty |
| 10 | Programme-specific eligibility | "Can I join M.Sc with a B.Com degree?" | `DATA_MISSING` | Eligibility matrix per programme |

## Data conflicts already known

- `kb_admission_fee_deadline_conflict` documents a contradiction between the
  admission page and the fee circular. The answer surfaces the conflict instead
  of picking a side; the office should confirm the correct date and the KB row
  should be replaced with the confirmed value.

## How to add data

1. Append records to `backend/data/kb.json`:
   ```json
   {
     "id": "kb_exam_schedule_bcom",
     "category": "exam",
     "text": "[KB: exam_schedule_bcom] B.Com semester exams start ..."
   }
   ```
2. Use one of the existing category values (`admission`, `campus`, `courses`,
   `exam`, `fees`, `events`, `notices`, `facilities`, `faculty`,
   `faculty_individual`, `sports`, `placement`, `rules`, `calendar`,
   `scholarships`). `scripts/rag.py` already maps questions to `exam`,
   `calendar`, `placement`, `rules` and `scholarships`.
3. Re-ingest into Supabase (chunks table) with the project's ingest script, then
   restart the API so the 5-minute document cache is dropped.
4. Re-run `py -m pytest tests -q` and ask the same question again — a grounded
   answer must include at least one source.

## Non-data gaps (engineering, tracked separately)

- `confidence` and `follow_ups` are returned but the UI shows them only when
  `SHOW_SOURCE_LINKS` / follow-up rendering is enabled.
- `STREAMING_ENABLED` is `false` in `frontend/lib/constants.ts`; the SSE
  endpoint is implemented and tested but not used by the UI yet.
- Source links are intentionally suppressed (`SHOW_SOURCE_LINKS = false`) because
  the KB `source_link` values are generic labels, not public URLs.
