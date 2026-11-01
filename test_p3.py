"""test_p3.py — Test P3 Reliability features: cache, rate limit, error handler, logging."""

import httpx

BASE_URL = "http://127.0.0.1:8000"

print("=" * 60)
print("P3 RELIABILITY TESTS")
print("=" * 60)

# Test 1: Health endpoint (enhanced with Supabase + cache checks)
print("\n--- Test 1: Enhanced /health ---")
try:
    r = httpx.get(BASE_URL + "/api/v1/health", timeout=10)
    data = r.json()
    print(f"Status: {r.status_code}")
    print(f"Server: {data['checks']['server']}")
    print(f"Supabase: {data['checks']['supabase']}")
    print(f"Cache: {data['checks']['cache']}")
except Exception as e:
    print(f"ERROR: {e}")

# Test 2: First chat (cache MISS - slow, real LLM call)
print("\n--- Test 2: Chat (cache MISS) ---")
try:
    r = httpx.post(BASE_URL + "/api/v1/chat", json={"question": "What are the fees for B.Com?"}, timeout=30)
    data = r.json()
    print(f"Status: {r.status_code}")
    print(f"Cached: {data.get('cached')}")
    print(f"Latency: {data.get('latency_ms')}ms")
    print(f"Provider: {data.get('llm_provider')}")
    print(f"Guardrail: {data.get('guardrail_passed')}")
except Exception as e:
    print(f"ERROR: {e}")

# Test 3: Same chat again (cache HIT - fast, no LLM call)
print("\n--- Test 3: Same chat (cache HIT) ---")
try:
    r = httpx.post(BASE_URL + "/api/v1/chat", json={"question": "What are the fees for B.Com?"}, timeout=30)
    data = r.json()
    print(f"Status: {r.status_code}")
    print(f"Cached: {data.get('cached')}")
    print(f"Latency: {data.get('latency_ms')}ms")
    print(f"Provider: {data.get('llm_provider')}")
    if data.get("cached"):
        print("  -> CACHE HIT! Instant response!")
except Exception as e:
    print(f"ERROR: {e}")

# Test 4: Cache stats
print("\n--- Test 4: Cache stats ---")
try:
    r = httpx.get(BASE_URL + "/api/v1/cache/stats", timeout=10)
    print(f"Status: {r.status_code}")
    print(f"Stats: {r.json()}")
except Exception as e:
    print(f"ERROR: {e}")

# Test 5: Validation error (empty question)
print("\n--- Test 5: Empty question (validation error) ---")
try:
    r = httpx.post(BASE_URL + "/api/v1/chat", json={"question": ""}, timeout=10)
    print(f"Status: {r.status_code}")
    print(f"Response: {r.json()}")
except Exception as e:
    print(f"ERROR: {e}")

# Test 6: Question too long
print("\n--- Test 6: Question too long ---")
try:
    r = httpx.post(BASE_URL + "/api/v1/chat", json={"question": "A" * 600}, timeout=10)
    print(f"Status: {r.status_code}")
    data = r.json()
    print(f"Error: {data.get('error', data.get('detail', 'unknown'))[:80]}")
except Exception as e:
    print(f"ERROR: {e}")

# Test 7: Chat logs saved to Supabase
print("\n--- Test 7: Chat logs in DB ---")
try:
    r = httpx.get(BASE_URL + "/api/v1/health", timeout=10)
    # Check chat_logs count via direct Supabase
    import os
    from dotenv import load_dotenv
    load_dotenv(r"D:\Srujan hackathon\codeX\backend\.env")
    key = os.environ.get("SUPABASE_SERVICE_KEY", "")
    url = os.environ.get("SUPABASE_URL", "")
    h = {"apikey": key, "Authorization": "Bearer " + key, "Content-Type": "application/json"}
    r2 = httpx.get(url + "/rest/v1/chat_logs?select=count", headers=h, timeout=10)
    count = r2.json()[0].get("count", 0)
    print(f"Chat logs in DB: {count}")
except Exception as e:
    print(f"ERROR: {e}")

print("\n" + "=" * 60)
print("ALL P3 TESTS COMPLETE")
print("=" * 60)
