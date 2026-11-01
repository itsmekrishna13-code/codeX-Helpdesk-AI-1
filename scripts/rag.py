"""rag.py — full RAG pipeline: retrieve -> build prompt -> call LLM -> return answer + sources."""

import sys
import os

# Add scripts directory to path
sys.path.insert(0, os.path.dirname(__file__))

from retriever import retrieve
from llm import call_llm
from guardrails import validate_input, check_guardrail


def detect_category(question: str) -> str:
    """
    Detect category from question keywords.
    
    Args:
        question: User's question
    
    Returns:
        str: category name (fees, admission, exam, etc.) or None
    """
    question_lower = question.lower()
    
    category_keywords = {
        "fees": ["fee", "fees", "cost", "payment", "tuition", "charges", "pay"],
        "admission": ["admission", "apply", "application", "enroll", "eligibility", "documents", "merit"],
        "exam": ["exam", "examination", "result", "schedule", "timetable", "attendance", "revaluation", "marks"],
    }
    
    for category, keywords in category_keywords.items():
        for keyword in keywords:
            if keyword in question_lower:
                return category
    
    return None


def build_prompt(question: str, chunks: list[dict]) -> str:
    """
    Build LLM prompt from question and retrieved chunks.
    
    Args:
        question: User's question
        chunks: Retrieved source chunks
    
    Returns:
        str: Formatted prompt for LLM
    """
    # Build context from chunks
    context_parts = []
    for i, chunk in enumerate(chunks, 1):
        content = chunk.get("content", "")
        category = chunk.get("category", "general")
        context_parts.append(f"[Source {i} | Category: {category}]\n{content}")
    
    context = "\n\n".join(context_parts)
    
    prompt = f"""You are a helpful assistant for B.K. Birla College, Kalyan. Answer the student's question based ONLY on the provided college information sources.

Rules:
1. Answer ONLY using information from the sources below
2. If the sources don't contain the answer, say "I don't have that information in the college database. Please contact the college office."
3. Be concise and helpful
4. Mention specific details (amounts, dates, deadlines) when available
5. Do NOT make up or guess information

College Information Sources:
{context}

Student Question: {question}

Answer:"""
    
    return prompt


def rag_answer(question: str) -> dict:
    """
    Full RAG pipeline: retrieve -> build prompt -> LLM -> guardrail check.
    
    Args:
        question: User's question
    
    Returns:
        dict: { "answer": str, "sources": list, "category": str, "llm_provider": str, "guardrail_passed": bool }
    """
    # Step 1: Validate input
    validation = validate_input(question)
    if not validation["valid"]:
        return {
            "answer": "I'm sorry, I couldn't process that question. " + (validation["error"] or ""),
            "sources": [],
            "category": None,
            "llm_provider": "none",
            "guardrail_passed": False,
        }
    
    question = validation["cleaned"]
    
    # Step 2: Detect category
    category = detect_category(question)
    
    # Step 3: Retrieve relevant chunks
    chunks = retrieve(query_category=category, match_count=4)
    
    # Step 4: Build prompt
    prompt = build_prompt(question, chunks)
    
    # Step 5: Call LLM (Groq primary, Gemini fallback)
    llm_result = call_llm(prompt, max_tokens=1024)
    answer = llm_result["text"]
    
    # Step 6: Guardrail check
    guardrail = check_guardrail(answer, chunks)
    
    if not guardrail["passed"]:
        return {
            "answer": guardrail["fallback_answer"],
            "sources": [],
            "category": category,
            "llm_provider": llm_result["provider"],
            "guardrail_passed": False,
        }
    
    # Step 7: Return success
    return {
        "answer": answer,
        "sources": chunks,
        "category": category,
        "llm_provider": llm_result["provider"],
        "guardrail_passed": True,
    }


if __name__ == "__main__":
    # Test full RAG pipeline
    test_questions = [
        "What are the fees for B.Com?",
        "How do I apply for admission?",
        "When are the exams this semester?",
    ]
    
    for q in test_questions:
        print("=" * 60)
        print("Question:", q)
        result = rag_answer(q)
        print("Category:", result["category"])
        print("LLM Provider:", result["llm_provider"])
        print("Guardrail Passed:", result["guardrail_passed"])
        print("Sources:", len(result["sources"]), "chunks")
        print("Answer:", result["answer"][:200])
        print()
