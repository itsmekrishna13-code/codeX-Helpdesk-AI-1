"""DEFECT-011: Test oversized input, emoji, and special characters."""
import sys
sys.path.insert(0, r'D:\Srujan hackathon\codeX')

# Import guardrails FIRST
from scripts.guardrails import HELPDESK_CONTACT_EN, HELPDESK_CONTACT_HI, HELPDESK_CONTACT_MR
print('Guardrails OK')

from scripts.smalltalk import detect_smalltalk, get_smalltalk_reply
import re

print('=== DEFECT-011: APP-LEVEL OVERSIZED/EMOJI/SPECIAL CHARS TESTS ===')
print()

# Test 1: Oversized input (>500 chars)
print('--- Test 1: Oversized input (>500 chars) ---')
long_q = 'what are the fees ' + 'X' * 500
result = detect_smalltalk(long_q)
print(f'Long question ({len(long_q)} chars) detected as: {result}')

print()

# Test 2: Emoji input
print('--- Test 2: Emoji input ---')
emoji_q = 'hi 🔥 😀 what are the fees 🔥'
result = detect_smalltalk(emoji_q)
print(f'Emoji question detected as: {result}')

print()

# Test 3: Special characters
print('--- Test 3: Special characters ---')
special_q = 'what about fees @#$%^&*()?'
result = detect_smalltalk(special_q)
print(f'Special chars question detected as: {result}')

print()

# Test 4: Very long question with greeting
print('--- Test 4: Long question with greeting ---')
long_greeting = 'hi ' + 'Y' * 600
result = detect_smalltalk(long_greeting)
print(f'Long greeting ({len(long_greeting)} chars) detected as: {result}')

print()
# Test get_smalltalk_reply for each type
print('--- Test get_smalltalk_reply ---')
for kind in ['thanks', 'bye', 'identity', 'help']:
    for lang in ['en']:
        try:
            reply = get_smalltalk_reply(kind, lang)
            has_special = bool(re.search(r'[^\w\s]', reply))
            print(f'{kind}/{lang}: reply_len={len(reply)}, has_special_chars={has_special}')
        except Exception as e:
            print(f'{kind}/{lang}: ERROR {e}')

print()
print('=== ALL TESTS COMPLETE ===')