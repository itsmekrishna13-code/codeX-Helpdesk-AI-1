"""Scan intent handling for EN/HI/MR."""
import sys
import os
# Add paths
sys.path.insert(0, r'D:\Srujan hackathon\codeX\backend')
sys.path.insert(0, r'D:\Srujan hackathon\codeX\backend\app')
sys.path.insert(0, r'D:\Srujan hackathon\codeX')

from scripts.smalltalk import detect_smalltalk, get_smalltalk_reply, _REPLIES, _THANKS, _BYE, _IDENTITY, _HELP

def test_intent(text, expected_kind, expected_lang, label):
    result = detect_smalltalk(text)
    status = 'PASS' if result == expected_kind else 'FAIL'
    r = result if result else 'None'
    e = expected_kind if expected_kind else 'None'
    # Avoid Devanagari in f-string by using format
    print(f'{status}: {label:15s} text={text:15s} result={r:8s} expected={e:8s}')

print('INTENT HANDLING SCAN - HINDI')
print('=' * 60)
hindi_thanks = [
    ('धन्यवाद', 'thanks', 'hi'),
    ('शुक्रिया', 'thanks', 'hi'),
    ('तुमचे आभार', 'thanks', 'hi'),
    ('आभारी आहे', 'thanks', 'mr'),
    ('खूप धन्यवाद', 'thanks', 'mr'),
]
for text, expected_kind, expected_lang in hindi_thanks:
    test_intent(text, expected_kind, expected_lang, 'hindi_thanks')

print()
print('MARATHI THANKS')
marathi_thanks = [
    ('आभारी आहे', 'thanks', 'mr'),
    ('खूप धन्यवाद', 'thanks', 'mr'),
    ('धन्यवाद', 'thanks', 'mr'),
]
for text, expected_kind, expected_lang in marathi_thanks:
    test_intent(text, expected_kind, expected_lang, 'marathi_thanks')

print()
print('HINDI BYE')
hindi_bye = [
    ('अलविदा', 'bye', 'hi'),
    ('पुन्हा भेटू', 'bye', 'mr'),
    ('चला आहे', 'bye', 'hi'),
]
for text, expected_kind, expected_lang in hindi_bye:
    test_intent(text, expected_kind, expected_lang, 'hindi_bye')

print()
print('MARATHI BYE')
marathi_bye = [
    ('पुन्हा भेटू', 'bye', 'mr'),
    ('आभारी आहे', 'bye', 'mr'),
]
for text, expected_kind, expected_lang in marathi_bye:
    test_intent(text, expected_kind, expected_lang, 'marathi_bye')

print()
print('HINDI IDENTITY')
hindi_identity = [
    ('मेरा नाम क्या है', 'identity', 'hi'),
    ('आप कौन हैं', 'identity', 'hi'),
    ('तुमका नाम', 'identity', 'hi'),
]
for text, expected_kind, expected_lang in hindi_identity:
    test_intent(text, expected_kind, expected_lang, 'hindi_identity')

print()
print('HINDI HELP')
hindi_help = [
    ('मदद', 'help', 'hi'),
    ('सहायता', 'help', 'hi'),
    ('काय करू शकता', 'help', 'hi'),
]
for text, expected_kind, expected_lang in hindi_help:
    test_intent(text, expected_kind, expected_lang, 'hindi_help')

print()
print('MARATHI HELP')
marathi_help = [
    ('मदद', 'help', 'mr'),
    ('सहायता', 'help', 'mr'),
]
for text, expected_kind, expected_lang in marathi_help:
    test_intent(text, expected_kind, expected_lang, 'marathi_help')

print()
print('ENGLISH INTENTS')
english_intents = [
    ('thanks', 'thanks', 'en'),
    ('bye', 'bye', 'en'),
    ('who are you', 'identity', 'en'),
    ('help', 'help', 'en'),
]
for text, expected_kind, expected_lang in english_intents:
    test_intent(text, expected_kind, expected_lang, 'english')