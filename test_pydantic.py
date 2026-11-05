"""Test Pydantic ChatRequest max_length validation."""
from pydantic import BaseModel, Field

class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=500, desc='Student question')
    session_id: str = Field(default='', desc='Session ID')
    language: str = Field(default='auto', desc='UI language')

# Test valid request
try:
    r = ChatRequest(question='hi', language='en')
    print(f'Valid question: OK, question={r.question!r}')
except Exception as e:
    print(f'Valid question: ERROR {e}')

# Test 500-char question (should work at the limit)
try:
    r = ChatRequest(question='a' * 500, language='en')
    print(f'500-char question: OK, len={len(r.question)}')
except Exception as e:
    print(f'500-char question: ERROR {e}')

# Test 501-char question (should fail)
try:
    r = ChatRequest(question='a' * 501, language='en')
    print(f'501-char question: OK (unexpected), len={len(r.question)}')
except Exception as e:
    print(f'501-char question: REJECTED as expected - {type(e).__name__}')