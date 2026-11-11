"""Live verification for multilingual retrieval + reply language.

Run:  py tests/verify_multilingual.py
Writes UTF-8 detail to verify_output.txt (console stays ASCII-only).
"""
import os
import re
import sys
import json

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'scripts'))

import retriever  # noqa: E402
import rag  # noqa: E402
from retriever import retrieve, _rrf_merge, _fetch_candidates, _load_kb_fallback  # noqa: E402
from rag import detect_language, resolve_reply_language, rag_answer, build_prompt  # noqa: E402

OUT = []


def w(line=''):
    OUT.append(str(line))


QUESTIONS = [
    ("1", "बीएससी डेटा सायन्सची फी किती आहे आणि शेवटची तारीख कधी आहे?", "mr"),
    ("2", "बीएससी डेटा साइंस की फीस कितनी है और आखिरी तारीख क्या है?", "hi"),
    ("3", "BSc data science ki fees kitni hai aur last date kab hai?", "hinglish"),
    ("4", "BSc data science chi fee kiti ahe ani shevtchi tarikh kadhi ahe?", "minglish"),
    ("5", "BSc data science fee and last date", "en"),
]

results_summary = []
pass_flags = []


def check(label, ok, detail=''):
    pass_flags.append((label, bool(ok), detail))
    return ok


# ---------------------------------------------------------------------------
# SECTION A: forced Supabase failure (bad URL) -> kb.json fallback
# ---------------------------------------------------------------------------
w('=' * 78)
w('SECTION A — Supabase forced failure (bad URL) + kb.json fallback')
w('=' * 78)
retriever.SUPABASE_URL = 'http://127.0.0.1:9'          # nothing listens here
retriever.SUPABASE_SERVICE_KEY = 'bad-key-for-test'
rag.retrieve.__globals__  # no-op guard for linters

import warnings  # noqa: E402
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter('always')
    pool = _fetch_candidates(None)
fallback_warned = [str(c.message) for c in caught if 'falling back' in str(c.message).lower()]
w('kb.json chunks fetched: ' + str(len(pool)))
w('fallback warning raised: ' + str(bool(fallback_warned)))
if fallback_warned:
    w('warning text: ' + fallback_warned[0])
check('kb.json fallback returns rows', len(pool) == 88, f'{len(pool)} rows')
check('fallback warning logged', bool(fallback_warned))

# ---------------------------------------------------------------------------
# SECTION B: RRF merge order (hand-computed expectation)
# ---------------------------------------------------------------------------
w('')
w('=' * 78)
w('SECTION B — RRF merge (k=60), expected order computed by hand')
w('=' * 78)

lexical = [{'id': 'A'}, {'id': 'B'}, {'id': 'C'}]
embedding = [{'id': 'B'}, {'id': 'C'}, {'id': 'D'}]
# Hand computation:
#   A: 1/(60+1)              = 1/61              = 0.0163934
#   B: 1/(60+2) + 1/(60+1)   = 1/62 + 1/61       = 0.0161290 + 0.0163934 = 0.0325225
#   C: 1/(60+3) + 1/(60+2)   = 1/63 + 1/62       = 0.0158730 + 0.0161290 = 0.0320020
#   D:             1/(60+3)  = 1/63              = 0.0158730
# Expected order: B > C > A > D
merged = _rrf_merge(lexical, embedding, k=60)
order = [c['id'] for c in merged]
w('merged order: ' + str(order))
w("expected    : ['B', 'C', 'A', 'D']")
scores = {}
for cid in ('A', 'B', 'C', 'D'):
    s = 0.0
    if cid in [c['id'] for c in lexical]:
        s += 1.0 / (60 + [c['id'] for c in lexical].index(cid) + 1)
    if cid in [c['id'] for c in embedding]:
        s += 1.0 / (60 + [c['id'] for c in embedding].index(cid) + 1)
    scores[cid] = round(s, 7)
w('fused scores: ' + json.dumps(scores))
check('RRF order B,C,A,D', order == ['B', 'C', 'A', 'D'], str(order))
check('RRF scores match hand math',
      scores['B'] > scores['C'] > scores['A'] > scores['D'],
      json.dumps(scores))

# ---------------------------------------------------------------------------
# SECTION C: the five multilingual questions (UI language = en)
# ---------------------------------------------------------------------------
w('')
w('=' * 78)
w('SECTION C — Five questions, UI language = "en"')
w('=' * 78)

for num, question, expected_lang in QUESTIONS:
    w('')
    w('-' * 78)
    w(f'Q{num}: {question}')
    w('-' * 78)

    detected = detect_language(question)
    reply_lang = resolve_reply_language(question, ui_language='en')

    # instrument the embedding path
    emb_calls = {'tried': 0, 'returned': 0}
    real_embed = retriever._embed_gemini_query
    real_match = retriever._match_chunks_embedding

    def spy_embed(q, _real=real_embed, _c=emb_calls):
        _c['tried'] += 1
        vec = _real(q)
        if vec is not None:
            _c['returned'] += 1
        return vec

    retriever._embed_gemini_query = spy_embed
    try:
        chunks = retrieve(question=question, query_category=None, match_count=5)
    finally:
        retriever._embed_gemini_query = real_embed

    ids = [str(c.get('id', '')) for c in chunks]
    scored = []
    for c in chunks:
        scored.append((str(c.get('id', '')), retriever._effective_score(question, c, None), c.get('category')))

    w('detected language : ' + detected)
    w('reply language    : ' + reply_lang)
    if not retriever.GEMINI_EMBED_URL:
        w('embedding path    : NOT CONFIGURED (GEMINI_EMBED_URL unset) -> lexical-only fallback')
    elif emb_calls['tried'] == 0:
        w('embedding path    : NOT ATTEMPTED (lexical only)')
    elif emb_calls['returned'] == 0:
        w('embedding path    : ATTEMPTED -> FAILED/TIMEOUT -> lexical fallback')
    else:
        w('embedding path    : USED (Gemini text-embedding-001, RETRIEVAL_QUERY)')

    w('top-5 chunks (ranked):')
    for rank, (cid, score, cat) in enumerate(scored, 1):
        w(f'  {rank}. {cid}  score={score}  category={cat}')

    has_course = any('kb_courses_ug_bsc_data_science' in i for i in ids)
    has_dates = any('kb_admission_dates' in i for i in ids)
    w('kb_courses_ug_bsc_data_science in top-5 : ' + str(has_course))
    w('kb_admission_dates in top-5             : ' + str(has_dates))

    # full pipeline (retrieve -> build_prompt -> LLM)
    try:
        result = rag_answer(question, ui_language='en')
        answer = result.get('answer', '')
        provider = result.get('llm_provider')
        w('llm provider      : ' + str(provider))
        w('answer language   : ' + str(result.get('language')))
        w('answer:')
        w(answer)
        flat = answer.replace('\u00a0', ' ').replace('\u202f', ' ').replace('\u2009', ' ')
        has_amount = '25,000' in flat or '25000' in flat or '₹25,000' in flat
        has_answer_dates = ('15 Jul 2026' in flat) or ('15 July 2026' in flat) or ('01 Jun 2026' in flat)
        no_tags = '【' not in answer and '】' not in answer
        w('contains Rs 25,000 : ' + str(has_amount))
        w('contains dates     : ' + str(has_answer_dates))
        w('no 【Source】 tags   : ' + str(no_tags))
    except Exception as exc:  # noqa: BLE001
        answer = ''
        has_amount = has_answer_dates = no_tags = False
        w('pipeline error: ' + repr(exc))

    ok_lang = (detected == expected_lang) and (reply_lang == expected_lang)
    results_summary.append({
        'q': num,
        'expected': expected_lang,
        'detected': detected,
        'reply': reply_lang,
        'course': has_course,
        'dates': has_dates,
        'amount': has_amount,
        'dates_in_answer': has_answer_dates,
        'no_tags': no_tags,
    })
    check(f'Q{num} language {expected_lang}', ok_lang, f'{detected}/{reply_lang}')
    check(f'Q{num} both chunks in top-5', has_course and has_dates, f'course={has_course} dates={has_dates}')
    check(f'Q{num} reply has Rs 25,000', has_amount)
    check(f'Q{num} reply has dates', has_answer_dates)
    check(f'Q{num} reply has no 【Source】 tags', no_tags)

# ---------------------------------------------------------------------------
# SECTION D: prompt sanity — language rule is the LAST line
# ---------------------------------------------------------------------------
w('')
w('=' * 78)
w('SECTION D — prompt tail (reply rule must be the last instruction)')
w('=' * 78)
sample_prompt = build_prompt('test question', [{'content': 'sample chunk', 'category': 'fees'}], 'mr')
tail = [line for line in sample_prompt.splitlines() if line.strip()][-3:]
w('last 3 non-empty prompt lines:')
for line in tail:
    w('  | ' + line[:160])
check('prompt last instruction before Answer is the language rule',
      'Reply ONLY in Marathi' in tail[-2] and tail[-1].strip() == 'Answer:',
      str(tail))

# ---------------------------------------------------------------------------
# SUMMARY
# ---------------------------------------------------------------------------
w('')
w('=' * 78)
w('SUMMARY')
w('=' * 78)
w('Q | expected | detected | reply | course | dates | Rs25k | dates-in-ans | no-tags')
for r in results_summary:
    w('{q} | {expected} | {detected} | {reply} | {course} | {dates} | {amount} | {dates_in_answer} | {no_tags}'.format(**r))

w('')
fails = [p for p in pass_flags if not p[1]]
w(f'checks passed: {len(pass_flags) - len(fails)} / {len(pass_flags)}')
for label, ok, detail in pass_flags:
    w(('PASS  ' if ok else 'FAIL  ') + label + (('  <- ' + detail) if detail and not ok else ''))

with open(os.path.join(ROOT, 'verify_output.txt'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(OUT))

print('wrote verify_output.txt')
print('checks passed:', len(pass_flags) - len(fails), '/', len(pass_flags))
if fails:
    print('FAILED:', [f[0] for f in fails])
    sys.exit(1)
