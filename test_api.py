"""test_api.py — Test the live API with real DB data."""

import httpx

BASE_URL = "http://127.0.0.1:8000"

questions = [
    "What are the fees for B.Com?",
    "What is the total fees for B.Sc?",
    "What are SC/ST fees?",
    "How do I apply for admission?",
    "When are the exams this semester?",
]

for q in questions:
    try:
        r = httpx.post(
            BASE_URL + "/api/v1/chat",
            json={"question": q},
            timeout=30,
        )
        data = r.json()
        
        status = "OK" if r.status_code == 200 else str(r.status_code)
        guard = "PASS" if data.get("guardrail_passed") else "FAIL"
        cat = data.get("category", "none") or "none"
        src_count = len(data.get("sources", []))
        answer = data.get("answer", "")[:80]
        provider = data.get("llm_provider", "none")
        
        print(f"[{status}] [{guard}] cat={cat:10} src={src_count} llm={provider}")
        print(f"  Q: {q}")
        print(f"  A: {answer}")
        print()
        
    except Exception as e:
        print(f"ERROR: {q}")
        print(f"  {e}")
        print()
