"""Add _has_question_words function and update greeting condition in main.py."""
import sys
sys.path.insert(0, r'D:\Srujan hackathon\codeX')

with open('backend/app/main.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the position to insert the helper function
# Insert after the docstring and main imports, before the chat endpoint
# Look for the pattern: "# codeX Helpdesk Chatbot" followed by blank lines and then the chat code
marker = "from fastapi import FastAPI"
idx = content.find(marker)
if idx == -1:
    print(f"Could not find marker '{marker}', trying alternative")
    # Try finding any import section
    markers = ["from fastapi", "import uvicorn", "import os"]
    for m in markers:
        idx = content.find(m)
        if idx != -1:
            marker = m
            break
    if idx == -1:
        print("No marker found, using line number approach")
        # Just append at the end of the file (before the last closing)
        # Actually, let's find line 273 area
        lines = content.split('\n')
        # Insert after line 272 (the ui_language line)
        helper = '''\n
def _has_question_words(text: str) -> bool:
    \"\"\"Check if text contains question words indicating it is not a pure greeting.\"\"\"
    import re
    question_words = {'what', 'how', 'why', 'when', 'where', 'which', 'who', 'whom'}
    normalized = text.lower()
    normalized = re.sub(r'[^\\w\\s\\u0900-\\u097F]', ' ', normalized)
    tokens = normalized.split()
    for token in tokens:
        clean = token.strip('.,;:!?\\'\"')
        if clean.lower() in question_words:
            return True
    return False

'''
        # Insert after line 272 (ui_language line)
        # Find the line starting with "    ui_language"
        for i, line in enumerate(lines := content.split('\n')):
            if 'ui_language' in line and i < 280:
                # Insert after this line
                new_lines = lines[:i+1] + [helper.strip()] + lines[i+1:]
                content = '\n'.join(new_lines)
                break
        content = '\n'.join(new_lines) if 'new_lines' in dir() else content
        print(f'Inserted helper at line {i+2}')
"