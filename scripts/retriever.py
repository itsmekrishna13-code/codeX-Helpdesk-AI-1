"""retriever.py — retrieve chunks from Supabase (with Mock Mode fallback)."""

import os
import json
import httpx

supabase_url = "https://ryazssfoxclwktbaohtq.supabase.co"
supabase_key = os.environ.get(
    "SUPABASE_SERVICE_KEY",
    "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InJ5YXpzc2ZveGNsd2t0YmFvaHRxIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc5MzQ1MjgxOCwiZXhwIjoyMTA5MDI4ODE4fQ.zdQqI8ZWgE0y2ZbM4PKo3ajzifsmbS0os7TlYh0W-hc",
)

headers = {
    "apikey": supabase_key,
    "Authorization": "Bearer " + supabase_key,
    "Content-Type": "application/json",
}

# Mock data for when DB is unavailable (P1 not fully complete)
MOCK_CHUNKS = {
    "fees": [
        {"id": "fee_001", "content": "B.K. Birla College fees structure: B.Com \u20b915,000/year, B.Sc \u20b918,000/year, B.A \u20b912,000/year. Fees include tuition, library, and exam charges. Payment due by 15th of each semester.", "category": "fees"},
        {"id": "fee_002", "content": "Additional charges: hostel accommodation \u20b98,000/semester, library deposit \u20b92,000 (refundable), examination fees \u20b91,200 per semester. Concession available for meritorious students.", "category": "fees"},
        {"id": "fee_003", "content": "Fee payment modes: Net banking, UPI, demand draft, or cash at college counter. Late fee of \u20b9500 applicable if not paid by due date.", "category": "fees"},
    ],
    "admission": [
        {"id": "adm_001", "content": "Admission open for B.A, B.Com, B.Sc programs for the 2024-25 academic year. Eligibility: Minimum 50% in Class 12/equivalent. Entrance exam not required for most programs.", "category": "admission"},
        {"id": "adm_002", "content": "Application process: Online application at bkbck.edu.in/admission. Required documents: Marksheet, Transfer Certificate, Caste certificate (if applicable), Passport photos.", "category": "admission"},
        {"id": "adm_003", "content": "Admission dates: Online portal opens June 1. First merit list July 15. Admission deadline August 15. Late admissions accepted with late fee up to September 30.", "category": "admission"},
    ],
    "exam": [
        {"id": "exam_001", "content": "Exam schedule: End-semester exams in December (Winter) and April/May (Summer). Theory exams 3 hours, practicals 2-3 hours. Time tables published 2 weeks before exams.", "category": "exam"},
        {"id": "exam_002", "content": "Result publication: Winter exam results in February, Summer exam results in July. Revaluation facility available within 10 days of result publication. Answer sheet viewing facility available on request.", "category": "exam"},
        {"id": "exam_003", "content": "Attendance requirement: Minimum 75% attendance required to appear for exams. Condonation facility: up to 10% shortfall with a fee of \u20b91,000 per subject.", "category": "exam"},
    ],
}


def retrieve(query_category: str = None, match_count: int = 4) -> list[dict]:
    """
    Retrieve chunks from Supabase via direct REST API (with Mock Mode fallback).
    
    Priority: 1) Try Supabase DB 2) Fall back to Mock Mode if DB unavailable
    
    Args:
        query_category: category to filter by (e.g., "fees", "exam", None for all)
        match_count: how many chunks to return
    
    Returns:
        List of dicts with: id, content, category
    """
    # Try Supabase DB first
    try:
        base_url = supabase_url + "/rest/v1/chunks"
        params = "?select=id,content,category"
        if query_category:
            params += "&category=eq." + str(query_category)
        params += "&limit=" + str(match_count)
        url = base_url + params
        
        resp = httpx.get(url, headers=headers, timeout=10)
        
        # Check if we got actual data (non-empty response)
        if resp.status_code == 200:
            data = resp.json()
            if data and len(data) > 0:
                chunks = []
                for row in data:
                    chunks.append({
                        "id": row.get("id"),
                        "content": row.get("content"),
                        "category": row.get("category"),
                    })
                return chunks
        
        # If DB returned empty or error, fall through to Mock Mode
        raise Exception("DB empty or error")

    except Exception:
        pass

    # Fall back to Mock Mode (DB unavailable / P1 not complete)
    print("DB unavailable -> using Mock Mode data for retrieval")
    
    # Get mock chunks for the requested category
    category_chunks = MOCK_CHUNKS.get(query_category, MOCK_CHUNKS["fees"])
    # Return up to match_count chunks (filter by category if specified)
    if query_category:
        chunks = [c for c in category_chunks if c.get("category") == query_category]
    else:
        chunks = category_chunks[:]
    return chunks[:match_count]


if __name__ == "__main__":
    # Test with fees category (Mock Mode since DB has 0 chunks)
    results = retrieve(query_category="fees", match_count=2)
    print("Retrieval test (fees, Mock Mode): " + str(len(results)) + " chunks found")
    for r in results:
        c = (r.get("content", "") or "")[:80] or "(empty)"
        cat = r.get("category", "unknown") or "unknown"
        print("   - " + c + " (category: " + cat + ")")
    
    # Test without category filter
    results2 = retrieve(query_category=None, match_count=2)
    print("Retrieval test (all, Mock Mode): " + str(len(results2)) + " chunks found")
    for r in results2:
        c = (r.get("content", "") or "")[:80] or "(empty)"
        cat = r.get("category", "unknown") or "unknown"
        print("   - " + c + " (category: " + cat + ")")