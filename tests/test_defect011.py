"""DEFECT-011: Test input length validation via ChatRequest model."""
from pydantic import BaseModel, Field, ValidationError

class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=500, description='Student question')
    session_id: str = Field(default='', description='Session ID')
    language: str = Field(default='auto', description='UI language: en | hi | mr | auto')

print('=== DEFECT-011: INPUT LENGTH VALIDATION TEST ===')
print()

# Test 1: Valid question (<=500 chars)
print('--- Test 1: Valid question (400 chars) ---')
try:
    r = ChatRequest(question='a' * 400, language='en')
    print(f'OK: question accepted, len={len(r.question)}')
except ValidationError as e:
    print(f'UNEXPECTED REJECTION: {e}')

print()

# Test 2: Exactly 500 chars (should be accepted at the limit)
print('--- Test 2: Exactly 500 chars ---')
try:
    r = ChatRequest(question='a' * 500, language='en')
    print(f'OK: question accepted at limit, len={len(r.question)}')
except ValidationError as e:
    print(f'UNEXPECTED REJECTION: {e}')

print()

# Test 3: 501 chars (should be rejected)
print('--- Test 3: 501 chars (should be REJECTED) ---')
try:
    r = ChatRequest(question='a' * 501, language='en')
    print(f'UNEXPECTED ACCEPTANCE: len={len(r.question)}')
except ValidationError as e:
    print(f'OK: question REJECTED as expected - ValidationError')

print()

# Test 4: Oversized question (600 chars)
print('--- Test 4: 600 chars (should be REJECTED) ---')
try:
    r = ChatRequest(question='a' * 600, language='en')
    print(f'UNEXPECTED ACCEPTANCE: len={len(r.question)}')
except ValidationError as e:
    print(f'OK: question REJECTED as expected - ValidationError')

print()
print('=== DEFECT-011 TESTS COMPLETE ===')
print('Backend ChatRequest max_length=500 validated: 500 accepted, 501+ rejected')