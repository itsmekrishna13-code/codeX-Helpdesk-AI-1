"""guardrails.py — input validation + output safety checks."""

import re

FALLBACK_ANSWER = "I don't have information about that in the university database. Please contact the college office for assistance."


def validate_input(question: str, max_chars: int = 500) -> dict:
    """
    Validate user input before processing.
    
    Args:
        question: User's question
        max_chars: Maximum allowed characters
    
    Returns:
        dict: { "valid": bool, "cleaned": str, "error": str | None }
    """
    if not question or not question.strip():
        return {"valid": False, "cleaned": "", "error": "Question is empty"}
    
    question = question.strip()
    
    if len(question) > max_chars:
        return {"valid": False, "cleaned": question[:max_chars], "error": "Question too long (max " + str(max_chars) + " chars)"}
    
    # Remove potential injection patterns (basic)
    question = re.sub(r'[<>"\';]', '', question)
    
    return {"valid": True, "cleaned": question, "error": None}


def check_guardrail(answer: str, sources: list[dict]) -> dict:
    """
    Check if answer passes guardrail rules.
    
    Rules:
    - Must have at least one source (or say "I don't know")
    - Answer must not be empty
    
    Args:
        answer: LLM-generated answer
        sources: Retrieved source chunks
    
    Returns:
        dict: { "passed": bool, "reason": str | None, "fallback_answer": str | None }
    """
    if not answer or not answer.strip():
        return {
            "passed": False,
            "reason": "Empty answer from LLM",
            "fallback_answer": "I'm sorry, I couldn't generate an answer. Please try again.",
        }
    
    # If no sources, force "I don't know" response
    if not sources or len(sources) == 0:
        return {
            "passed": False,
            "reason": "No relevant sources found",
            "fallback_answer": FALLBACK_ANSWER,
        }
    
    # Check if LLM said "I don't know" — allow it
    lower_answer = answer.lower()
    dont_know_phrases = [
        "i don't know",
        "i do not know",
        "i don't have information",
        "i do not have information",
        "i don't have that information",
        "i'm not sure",
        "i am not sure",
        "cannot find",
        "can't find",
        "no information",
    ]
    for phrase in dont_know_phrases:
        if phrase in lower_answer:
            return {"passed": True, "reason": None, "fallback_answer": None}

    # A provider-failure message must never be treated as a grounded answer.
    failure_phrases = [
        "couldn't get a response from the ai",
        "could not get a response from the ai",
        "ai service is busy",
    ]
    for phrase in failure_phrases:
        if phrase in lower_answer:
            return {
                "passed": False,
                "reason": "LLM provider failure",
                "fallback_answer": "The AI service is busy right now. Please try again in a moment.",
            }

    # Pass
    return {"passed": True, "reason": None, "fallback_answer": None}


def is_off_topic(question: str) -> bool:
    """Basic check if a question is clearly outside the university helpdesk scope."""
    off_topic_keywords = [
        "weather", "cricket score", "world cup", "movie", "song lyrics", "recipe",
        "stock price", "bitcoin", "football", "politics", "joke", "election",
        "salary", "horoscope", "lottery",
    ]
    lower_q = question.lower()
    return any(keyword in lower_q for keyword in off_topic_keywords)


def asks_for_personal_record(question: str) -> bool:
    """Detect requests for a specific student's private record.

    Asking *where* a result can be checked is a policy question and stays
    allowed; asking for the value of one's own record is refused.
    """
    lower_q = question.lower()
    if " my " not in " " + lower_q + " ":
        return False

    personal_terms = ["attendance", "marks", "result", "fee status", "application status", "admit card"]
    if not any(term in lower_q for term in personal_terms):
        return False

    # Location / how-to phrasing ("where can I check my result") is not a
    # request to read the record itself.
    informational = ["where", "how can i", "how do i", "how to", "check", "find", "download", "link"]
    return not any(phrase in lower_q for phrase in informational)


if __name__ == "__main__":
    # Test validate_input
    print("Testing validate_input...")
    result = validate_input("What are the fees for B.Com?")
    print("  Valid Q:", result["valid"], "-", result["cleaned"][:40])
    
    result = validate_input("")
    print("  Empty Q:", result["valid"], "-", result["error"])
    
    result = validate_input("A" * 600)
    print("  Long Q:", result["valid"], "-", result["error"])
    
    # Test check_guardrail
    print("\nTesting check_guardrail...")
    
    result = check_guardrail("B.Com fees are 15000/year.", [{"id": "fee_001", "content": "..."}])
    print("  With sources:", result["passed"])
    
    result = check_guardrail("B.Com fees are 15000/year.", [])
    print("  No sources:", result["passed"], "-", result["reason"])
    
    result = check_guardrail("", [{"id": "fee_001", "content": "..."}])
    print("  Empty answer:", result["passed"], "-", result["reason"])
    
    # Test is_off_topic
    print("\nTesting is_off_topic...")
    print("  College Q:", is_off_topic("What are fees?"))
    print("  Off-topic Q:", is_off_topic("What is cricket score?"))
