"""Live verification for the 8-question hybrid RAG acceptance criteria."""
import os
import sys
import json

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'scripts'))

import retriever
import rag
from retriever import retrieve, _rrf_merge, _fetch_candidates, _load_kb_fallback
from rag import detect_language, resolve_reply_language, rag_answer, build_prompt

OUT = []
def w(line=''):
    OUT.append(str(line))

QUESTIONS = [
    ("1", "बीएससी डेटा सायन्सची फी किती आहे आणि शेवटची तारीख कधी आहे?", "mr"),
    ("2", "बीएससी डेटा साइंस की फीस कितनी है और आखिरी तारीख क्या है?", "hi"),
    ("3", "BSc data science ki fees kitni hai aur last date kab hai?", "hinglish"),
    ("4", "BSc data science chi fee kiti ahe ani shevtchi tarikh kadhi ahe?", "minglish"),
    ("5", "BSc data science fee and last date", "en"),
    ("6", "हॉस्टेल सुविधा काय आहेत?", "mr"),
    ("7", "ग्रंथालय कधी उघडे असते?", "mr"),
    ("8", "scholarship kaise milegi?", "hinglish"),
]

# Section A: bad URL fallback
w('=' * 78)
w('SECTION A - Supabase forced failure (bad URL) + kb.json fallback')
w('=' * 78)
retriever.SUPABASE_URL = 'http://127.0.0.1:9'
retriever.SUPABASE_SERVICE_KEY = 'bad-key-for-test'
import warnings
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter('always')
    pool = _fetch_candidates(None)
fallback_warned = [str(c.message) for c in caught if 'falling back' in str(c.message).lower()]
w('kb.json chunks fetched: ' + str(len(pool)))
w('fallback warning raised: ' + str(bool(fallback_warned)))
w('')

# Section B: 8 questions in live mode (restore credentials)
retriever.SUPABASE_URL = os.environ.get('SUPABASE_URL', '').rstrip('/')
retriever.SUPABASE_SERVICE_KEY = os.environ.get('SUPABASE_SERVICE_KEY', '')

w('=' * 78)
w('SECTION B - 8 questions, UI language = "en"')
w('=' * 78)

results = []
pass_flags = []
def check(label, ok, detail=''):
    pass_flags.append((label, bool(ok), detail))

for num, question, expected_lang in QUESTIONS:
    w('')
    w('-' * 78)
    w(f'Q{num}: {question}')
    w('-' * 78)
    detected = detect_language(question)
    reply_lang = resolve_reply_language(question, ui_language='en')

    emb_calls = {'tried': 0, 'returned': 0}
    real_embed = retriever._embed_gemini_query
    def spy_embed(q, _real=real_embed, _c=emb_calls):
        _c['tried'] += 1
        vec = _real(q)
        if vec is not None:
            _c['returned'] += 1
        return vec
    retriever._embed_gemini_query = spy_embed
    try:
        chunks = retrieve(question=question, query_category=rag.detect_category(question), match_count=5)
    finally:
        retriever._embed_gemini_query = real_embed

    ids = [str(c.get('id', '')) for c in chunks]
    scored = [(str(c.get('id', '')), retriever._effective_score(question, c, rag.detect_category(question)), c.get('category')) for c in chunks]

    w('detected language : ' + detected)
    w('reply language    : ' + reply_lang)
    diag = retriever.embedding_diagnostics()
    if diag.get('query_embedding', '').startswith('ok'):
        w('embedding path    : query embedding OK (' + diag['query_embedding'] + '); match_chunks: ' + diag.get('match_call', ''))
        if '0 usable' in diag.get('match_call', '') or '0 rows' in diag.get('match_call', ''):
            w('  -> ranking used: LEXICAL (stored chunk vectors are zero placeholders; '
              'run scripts/reembed_chunks.py --apply to enable hybrid)')
        else:
            w('  -> ranking used: HYBRID (lexical + embedding via RRF)')
    else:
        w('embedding path    : NOT USED (' + diag.get('query_embedding', 'unknown') + ') -> lexical fallback')
    w('top-5 chunks (ranked):')
    for rank, (cid, score, cat) in enumerate(scored, 1):
        w(f'  {rank}. {cid}  score={score}  category={cat}')
    w('embedding diag    : ' + json.dumps(diag))

    has_course = 'kb_courses_ug_bsc_data_science' in ids
    has_dates = 'kb_admission_dates' in ids
    relevant = {'6': 'kb_facilities_hostel', '7': 'kb_facilities_library', '8': 'kb_facilities_scholarships'}.get(num)
    has_relevant = (relevant in ids) if relevant else None

    try:
        result = rag_answer(question, ui_language='en')
        answer = result.get('answer', '')
        w('llm provider      : ' + str(result.get('llm_provider')))
        w('answer language   : ' + str(result.get('language')))
        w('answer:')
        w(answer)
        flat = answer.replace('\u00a0', ' ')
        has_passed = 'passed' in flat.lower() or 'पास' in flat
        has_open = 'open' in flat.lower() or 'उघड' in flat
        no_tags = '【' not in answer and '】' not in answer
        w('no 【Source】 tags : ' + str(no_tags))
        if num in ('1', '2', '3', '4'):
            w('reply says deadline PASSED : ' + str(has_passed))
            w('reply says tuition window open : ' + str(has_open))
    except Exception as exc:
        answer = ''
        no_tags = False
        w('pipeline error: ' + repr(exc))

    ok_lang = (detected == expected_lang) and (reply_lang == expected_lang)
    results.append((num, expected_lang, detected, reply_lang, has_course, has_dates, has_relevant, no_tags))
    check(f'Q{num} language {expected_lang}', ok_lang, f'{detected}/{reply_lang}')
    if num in ('1', '2', '3', '4', '5'):
        check(f'Q{num} both kb ids in top-5', has_course and has_dates, f'course={has_course} dates={has_dates}')
    if relevant:
        check(f'Q{num} relevant chunk in top-5', has_relevant, f'{relevant}={has_relevant}')
    check(f'Q{num} no 【Source】 tags', no_tags)

# Section C: greeting + English question
w('')
w('=' * 78)
w('SECTION C - greeting + plain English question')
w('=' * 78)
from greeting import is_greeting
w('greeting "hi" -> ' + str(is_greeting('hi', 'en')))
r = rag_answer('What are the fees for B.Com?', ui_language='en')
w('English Q provider=' + str(r.get('llm_provider')) + ' lang=' + str(r.get('language')))
w('answer: ' + str(r.get('answer', ''))[:200])

# Summary
w('')
w('=' * 78)
w('SUMMARY')
w('=' * 78)
w('Q | expected | detected | reply | course | dates | relevant | no-tags')
for (num, exp, det, rep, hc, hd, hr, nt) in results:
    w(f'{num} | {exp} | {det} | {rep} | {hc} | {hd} | {hr} | {nt}')
w('')
fails = [p for p in pass_flags if not p[1]]
w(f'checks passed: {len(pass_flags) - len(fails)} / {len(pass_flags)}')
for label, ok, detail in pass_flags:
    w(('PASS  ' if ok else 'FAIL  ') + label + (('  <- ' + detail) if detail and not ok else ''))

with open(os.path.join(ROOT, 'verify_hybrid_8.txt'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(OUT))
print('wrote verify_hybrid_8.txt')
print('checks passed:', len(pass_flags) - len(fails), '/', len(pass_flags))
if fails:
    print('FAILED:', [f[0] for f in fails])
    sys.exit(1)
