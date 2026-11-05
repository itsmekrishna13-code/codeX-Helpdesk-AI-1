"""Scan greeting matrix."""
import sys
sys.path.insert(0, r'D:\Srujan hackathon\codeX')
from scripts.greeting import detect_language, is_greeting, get_greeting_reply

test_cases = [
    # Pure greetings should return True
    ('hi', 'en', True),
    ('hello', 'en', True),
    ('hey', 'en', True),
    ('good morning', 'en', True),
    ('namaste', 'hi', True),
    ('नमस्ते', 'hi', True),
    ('नमस्कार', 'hi', True),
    ('ram ram', 'hi', True),
    ('namaskar', 'mr', True),
    ('नमस्कार', 'mr', True),
    # Greeting + question should be False for is_greeting (fall through to RAG)
    ('hi what are the fees', 'en', False),
    ('hello bcom fees', 'en', False),
    ('नमस्ते बीकॉम फीस', 'hi', False),
    ('namaskar bcom chi fee kiti', 'mr', False),
]

print('GREETING MATRIX SCAN')
print('=' * 60)
all_pass = True
for text, lang, expected_is_greeting in test_cases:
    detected = detect_language(text, lang)
    is_gr = is_greeting(text, detected)
    result = 'PASS' if is_gr == expected_is_greeting else 'FAIL'
    if result != 'PASS':
        all_pass = False
    r = 'YES' if is_gr else 'NO'
    e = 'YES' if expected_is_greeting else 'NO'
    print(f'{result}: is_greeting={is_gr} (expected {e}) lang_detected={detected} text={text!r:20} lang={lang}')

print()
overall = 'ALL PASS' if all_pass else 'SOME FAIL'
print(f'Overall: {overall}')