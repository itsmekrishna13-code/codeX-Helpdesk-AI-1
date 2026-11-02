"""llm.py — Groq primary LLM call with Groq secondary and Gemini fallback."""

import os

import httpx
from dotenv import load_dotenv

# Resolve .env relative to the repo, never a machine-specific absolute path.
load_dotenv()

groq_key = os.environ.get("GROQ_API_KEY", "")
gemini_key = os.environ.get("GEMINI_API_KEY", "")

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "openai/gpt-oss-120b"
# Second Groq model — separate rate-limit bucket, used before the Gemini fallback.
GROQ_FALLBACK_MODEL = "openai/gpt-oss-20b"

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key="


def _groq_request(prompt: str, max_tokens: int, model: str) -> dict:
    if not groq_key:
        return {"text": "", "provider": "groq", "status": "error", "reason": "no_api_key"}

    try:
        resp = httpx.post(
            GROQ_URL,
            headers={
                "Authorization": "Bearer " + groq_key,
                "Content-Type": "application/json",
            },
            json={
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": max_tokens,
                "temperature": 0.3,
            },
            timeout=30,
        )
        if resp.status_code == 200:
            data = resp.json()
            message = data.get("choices", [{}])[0].get("message", {})
            text = (message.get("content") or "").strip()
            if not text:
                reason = "empty_content finish_reason=" + str(
                    data.get("choices", [{}])[0].get("finish_reason", "unknown")
                )
                print("Groq response error: " + reason)
                return {"text": "", "provider": "groq", "status": "error", "reason": reason}
            provider = "groq" if model == GROQ_MODEL else "groq-secondary"
            return {"text": text, "provider": provider, "status": "ok"}

        reason = str(resp.status_code) + " " + resp.text[:200]
        print("Groq HTTP error (" + model + "): " + reason)
        return {"text": "", "provider": "groq", "status": "error", "reason": reason}
    except Exception as e:
        return {"text": "", "provider": "groq", "status": "error", "reason": str(e)[:200]}


def call_groq(prompt: str, max_tokens: int = 512) -> dict:
    """Call the primary Groq model."""
    return _groq_request(prompt, max_tokens, GROQ_MODEL)


def call_groq_secondary(prompt: str, max_tokens: int = 512) -> dict:
    """Call the secondary Groq model (separate TPM bucket)."""
    result = _groq_request(prompt, max_tokens, GROQ_FALLBACK_MODEL)
    if result["status"] == "ok":
        result["provider"] = "groq-secondary"
    return result


def call_gemini(prompt: str, max_tokens: int = 512) -> dict:
    """Call Gemini (final fallback)."""
    if not gemini_key:
        return {"text": "", "provider": "gemini", "status": "error", "reason": "no_api_key"}
    
    try:
        url = GEMINI_URL + gemini_key
        resp = httpx.post(
            url,
            headers={"Content-Type": "application/json"},
            json={
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"maxOutputTokens": max_tokens, "temperature": 0.3},
            },
            timeout=30,
        )
        if resp.status_code == 200:
            data = resp.json()
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            return {"text": text, "provider": "gemini", "status": "ok"}
        else:
            return {"text": "", "provider": "gemini", "status": "error", "reason": str(resp.status_code) + " " + resp.text[:200]}
    except Exception as e:
        return {"text": "", "provider": "gemini", "status": "error", "reason": str(e)[:200]}


def call_llm(prompt: str, max_tokens: int = 512) -> dict:
    """Call the LLM chain: Groq primary -> Groq secondary -> Gemini.

    Returns status "error" with empty text when every provider fails, so the
    caller can show an honest "service busy" message instead of a fake answer.
    """
    result = call_groq(prompt, max_tokens)
    if result["status"] == "ok":
        return result

    print("Groq primary failed -> trying Groq secondary")
    result = call_groq_secondary(prompt, max_tokens)
    if result["status"] == "ok":
        return result

    print("Groq secondary failed -> trying Gemini")
    result = call_gemini(prompt, max_tokens)
    if result["status"] == "ok":
        return result

    return {
        "text": "",
        "provider": "none",
        "status": "error",
        "reason": "all_providers_failed",
    }


if __name__ == "__main__":
    # Test Groq call
    print("Testing Groq...")
    result = call_groq("Say hello in one word.")
    print("Groq result:", result["status"], "-", result["provider"])
    if result["status"] == "ok":
        print("  Text:", result["text"][:50])
    else:
        print("  Reason:", result.get("reason", "")[:100])
    
    # Test Gemini fallback
    print("\nTesting Gemini...")
    result = call_gemini("Say hello in one word.")
    print("Gemini result:", result["status"], "-", result["provider"])
    if result["status"] == "ok":
        print("  Text:", result["text"][:50])
    else:
        print("  Reason:", result.get("reason", "")[:100])
    
    # Test call_llm with fallback
    print("\nTesting call_llm (Groq primary -> Gemini fallback)...")
    result = call_llm("What is 2+2? Answer with just the number.")
    print("call_llm result:", result["status"], "-", result["provider"])
    print("  Text:", result["text"][:50])
