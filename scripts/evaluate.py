"""evaluate.py — run the evaluation set against the RAG pipeline.

Modes:
    py scripts/evaluate.py --local                 # in-process, no server needed
    py scripts/evaluate.py --base-url <url>        # against a running deployment

Writes evals/results.json and prints a summary. Automated metrics cover
grounding, category routing, unknown-question handling and latency. Answer
correctness still needs a human read of the stored answers.
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import httpx
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / "backend" / ".env")
sys.path.insert(0, str(ROOT / "scripts"))

QUESTIONS_PATH = ROOT / "evals" / "questions.jsonl"
RESULTS_PATH = ROOT / "evals" / "results.json"

DONT_KNOW_MARKERS = [
    "i don't know",
    "i do not know",
    "i don't have",
    "i do not have",
    "cannot find",
    "can't find",
    "no information",
    "not sure",
    "जानकारी नहीं",
    "माहिती नाही",
    "पता नहीं",
]


def load_questions(limit: int | None = None) -> list[dict]:
    items = []
    with QUESTIONS_PATH.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    return items[:limit] if limit else items


def ask_local(question: str) -> dict:
    from rag import rag_answer

    started = time.time()
    result = rag_answer(question)
    return {
        "answer": result.get("answer", ""),
        "sources": result.get("sources", []),
        "category": result.get("category"),
        "language": result.get("language"),
        "llm_provider": result.get("llm_provider"),
        "guardrail_passed": result.get("guardrail_passed", False),
        "cached": False,
        "latency_ms": int((time.time() - started) * 1000),
    }


def ask_remote(base_url: str, question: str, session_id: str) -> dict:
    payload = {"question": question, "session_id": session_id}
    for attempt in range(2):
        response = httpx.post(base_url.rstrip("/") + "/api/v1/chat", json=payload, timeout=120)
        if response.status_code == 429 and attempt == 0:
            print("   rate limited, waiting 25s")
            time.sleep(25)
            continue
        response.raise_for_status()
        return response.json()
    raise RuntimeError("rate limited twice")


def looks_like_dont_know(answer: str) -> bool:
    lowered = (answer or "").lower()
    return any(marker in lowered for marker in DONT_KNOW_MARKERS)


def grade(question: dict, response: dict) -> dict:
    sources = response.get("sources") or []
    dont_know = looks_like_dont_know(response.get("answer", ""))
    # "Grounded" means a real answer backed by sources — an explicit
    # "I don't know" with sources attached is not a grounded answer.
    grounded = bool(response.get("guardrail_passed")) and len(sources) > 0 and not dont_know
    expected_category = question.get("expected_category")
    category_ok = expected_category is None or response.get("category") == expected_category
    unknown_ok = None
    if question.get("type") == "unknown":
        unknown_ok = (not response.get("guardrail_passed")) or looks_like_dont_know(response.get("answer", ""))
    return {
        "grounded": grounded,
        "category_ok": category_ok,
        "unknown_ok": unknown_ok,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate the RAG pipeline")
    parser.add_argument("--base-url", default="https://codex-helpdesk-api.onrender.com")
    parser.add_argument("--local", action="store_true", help="run in-process instead of over HTTP")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--delay", type=float, default=3.2, help="seconds between remote requests")
    parser.add_argument("--out", default=str(RESULTS_PATH))
    args = parser.parse_args()

    questions = load_questions(args.limit)
    session_id = "eval-" + time.strftime("%Y%m%d-%H%M%S")
    records = []

    print(f"Evaluating {len(questions)} questions | mode={'local' if args.local else args.base_url}")

    for index, question in enumerate(questions, 1):
        try:
            if args.local:
                response = ask_local(question["question"])
            else:
                response = ask_remote(args.base_url, question["question"], session_id)
        except Exception as exc:
            response = {
                "answer": "",
                "sources": [],
                "category": None,
                "guardrail_passed": False,
                "llm_provider": "error",
                "latency_ms": 0,
                "cached": False,
                "error": str(exc)[:200],
            }

        verdict = grade(question, response)
        record = {
            **question,
            "answer": response.get("answer", ""),
            "sources": [
                {"category": s.get("category"), "content": (s.get("content") or "")[:400]}
                for s in (response.get("sources") or [])
            ],
            "source_count": len(response.get("sources") or []),
            "detected_category": response.get("category"),
            "detected_language": response.get("language"),
            "llm_provider": response.get("llm_provider"),
            "guardrail_passed": response.get("guardrail_passed"),
            "cached": response.get("cached"),
            "latency_ms": response.get("latency_ms", 0),
            **verdict,
        }
        records.append(record)

        if question.get("type") == "unknown":
            flag = "OK " if verdict["unknown_ok"] else "REV"
        else:
            flag = "OK " if (verdict["grounded"] and verdict["category_ok"]) else "REV"
        print(f"[{index:02d}/{len(questions)}] {flag} {question['id']:8} {record['latency_ms']:>6}ms "
              f"src={record['source_count']} cat={record['detected_category']}")

        if not args.local and index < len(questions):
            time.sleep(args.delay)

    output = {
        "run_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "mode": "local" if args.local else args.base_url,
        "total": len(records),
        "records": records,
    }
    Path(args.out).write_text(json.dumps(output, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\nResults written: {args.out}")

    # ---------- summary ----------
    in_scope = [r for r in records if r["type"] == "in_scope"]
    unknown = [r for r in records if r["type"] == "unknown"]

    print("\n=== SUMMARY ===")
    print(f"total questions        : {len(records)}")
    print(f"in-scope grounded      : {sum(r['grounded'] for r in in_scope)}/{len(in_scope)}")
    print(f"category correct       : {sum(r['category_ok'] for r in in_scope)}/{len(in_scope)}")
    print(f"unknown handled        : {sum(bool(r['unknown_ok']) for r in unknown)}/{len(unknown)}")
    print(f"errors                 : {sum(1 for r in records if r['llm_provider'] == 'error')}")

    by_lang = defaultdict(list)
    for record in in_scope:
        by_lang[record["lang"]].append(record)
    print("\nPer language (grounded / total, category accuracy):")
    for lang, items in sorted(by_lang.items()):
        grounded = sum(r["grounded"] for r in items)
        correct = sum(r["category_ok"] for r in items)
        print(f"  {lang:9} {grounded}/{len(items)} grounded | {correct}/{len(items)} category")

    latencies = [r["latency_ms"] for r in records if r["latency_ms"]]
    if latencies:
        print(f"\nLatency ms: median={statistics.median(latencies):.0f} "
              f"max={max(latencies)} p95={sorted(latencies)[int(len(latencies) * 0.95) - 1]}")

    providers = Counter(r["llm_provider"] for r in records)
    print("Providers:", dict(providers))

    review = [r["id"] for r in records if (r["type"] == "in_scope" and not r["grounded"])
              or r["unknown_ok"] is False or not r["category_ok"]]
    if review:
        print("\nNeeds manual review:", ", ".join(review))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
