"""Fix main.py greeting fast-path to skip question-containing greetings."""
import sys
sys.path.insert(0, r'D:\Srujan hackathon\codeX')

with open('backend/app/main.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Add _has_question_words helper function before the chat endpoint
# Find a good place to insert it - after the imports section, before the chat endpoint
# Let's find the chat endpoint start
idx = content.find('# Generate session_id if not provided')
if idx == -1:
    print("Could not find session_id marker")
    sys.exit(1)

# Insert the _has_question_words function before the chat endpoint
helper = '''\n
def _has_question_words(text: str) -> bool:
    """Check if the text contains question words that indicate it's not a pure greeting."""
    question_words = {"what", "how", "why", "when", "where", "which", "who", "whom"}
    normalized = text.lower()
    # Normalize: keep devanagari, letters, replace rest
    import re
    normalized = re.sub(r"[^\w\s\u0900-\u097F]", " ", normalized)
    tokens = normalized.split()
    for token in tokens:
        # Strip punctuation from token
        clean = token.strip(".,;:!?'\"")
        if clean.lower() in question_words:
            return True
    return False

'''
# Insert before the comment "# Generate session_id if not provided"
# Actually, let's insert it near the top of the file, after the docstring
docend = content.find("\n\n# codeX Helpdesk")
if docend == -1:
    docend = content.find("\n\n# codeX")
if docend == -1:
    print("Could not find doc end marker")
    sys.exit(1)

content = content[:docend] + helper + content[docend:]

# Now modify the greeting fast-path condition
old = '''    lang = detect_language(request.question, ui_language)
    if is_greeting(request.question, lang):'''
new = '''    lang = detect_language(request.question, ui_language)
    # Pure greeting — no question content — answer instantly.
    # If the user combined a greeting with a question (e.g. "hi what are the fees"),
    # the greeting fast-path is skipped and the question goes to the RAG pipeline.
    if is_greeting(request.question, lang) and not _has_question_words(request.question):'''
if old in content:
    content = content.replace(old, new)
    print('Greeting condition updated')
else:
    print('Old string not found for replacement')
    # Show context
    lines = content.split('\n')
    for i, line in enumerate(lines[273:285], start=274):
        print(f'{i}: {line!r}')

with open('backend/app/main.py', 'w', encoding='utf-8') as f:
    f.write(content)
print('File updated successfully')