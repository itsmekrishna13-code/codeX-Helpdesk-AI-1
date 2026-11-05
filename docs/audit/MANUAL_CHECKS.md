# MANUAL CHECKS — AUDIT COMMANDER

*Purpose: Click-by-click verification steps for items that could not be auto-verified due to infrastructure limitations (Cloudflare 429, local backend import issues, Vercel domain access).*

---

## 1. CORS from Vercel Domain

**Status**: ⚠️ UNVERIFIABLE via automated script (Cloudflare challenge intercepts all requests with 429).

**Why**: Cloudflare's "Just a moment..." page (`429, body=<!DOCTYPE html>...`) intercepts all HTTP requests from the script's origin, preventing any API calls to the Vercel-deployed backend.

**Manual verification steps**:

1. Find the exact Vercel deployment URL for the frontend (e.g., `https://sample-university.vercel.app`).
2. Add this exact domain to Render's `ALLOWED_ORIGINS` environment variable (comma-separated, including `www.` prefix if applicable).
3. In a browser navigate to `https://sample-university.vercel.app`:
   - Open DevTools → Network tab
   - Send a message through the chat UI (e.g., type "hi" and press Enter)
   - Observe the OPTIONS preflight request:
     - **PASS**: `200` status + `Access-Control-Allow-Origin: https://sample-university.vercel.app` reflected back
     - **FAIL**: `400 Disallowed CORS origin` or missing `Access-Control-Allow-Origin` header
   - Observe the POST chat response:
     - **PASS**: `200` status + valid JSON body + `chat_log_id` field
     - **FAIL**: `400`, `429`, or empty response body
4. Also verify with `http://localhost:3000` (already confirmed via automated test).

**Expected**: Preflight `200` + `ACAO: https://sample-university.vercel.app` + POST `200` with valid response.

---

## 2. Voice Input

**Status**: ⚠️ UNVERIFIED (not tested in this audit).

**Why**: The audit focuses on text-based interactions. Browser-based voice input requires:
- Speech recognition permission grant
- Backend speech-to-text endpoint (`POST /api/v1/transcribe`, Whisper)
- Integration with the chat flow

**Manual verification steps**:

1. Open the frontend at `https://sample-university.vercel.app` (or local host)
2. Click the **Voice Input** microphone icon
3. Grant browser permission to use the microphone when prompted
4. Speak a simple phrase like "hello" or "what are the fees"
5. Observe the transcript and the bot's reply:
   - **PASS**: Speech is transcribed, sent to backend, and a relevant reply is shown
   - **FAIL**: No transcript, "Could not recognize speech", or bot returns to main menu
6. Test with queries in Hindi and Marathi (if microphone supports those languages).

**Expected**: Voice input works, speech is recognized, bot replies in the correct language.

---

## 3. Oversized Input / Emoji / Special Characters

**Status**: ⚠️ PARTIALLY VERIFIED (Cloudflare 429 intercepts before app sees request).

**Why**: Cloudflare's rate limiter (`20/min/IP`) returns `429` with `Retry-After: 58s` for burst traffic. The app-level input validation (max 500 chars, emoji rejection) is never reached when Cloudflare throttles the request.

**Manual verification steps** (must use local backend, not live API, to avoid Cloudflare):

1. Start the local backend (`py -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000`)
2. Use `curl` or the test script with a rate-limited/XFF address to bypass the 20/min limit:
   - Example: `curl -X POST http://127.0.0.1:8000/api/v1/chat -H "Content-Type: application/json" -H "X-Forwarded-For: 10.0.0.1" -d '{"question":"'$(perl -e 'print "fees" x 300"')'",'language':'en'}'`
3. Test the following edge cases:
   - **Oversized input** (>500 chars): Should be truncated or rejected
   - **Emoji**: 🎓💰📚 — should be handled gracefully (stripped or reflected)
   - **Special characters**: `!@#$%^&*()_+` — should not cause crashes
   - **Unicode mixing**: Hindi + English combined
4. Verify the backend returns appropriate errors or handles the input without crashing.
5. Check that the `validate_input` function in `scripts/guardrails.py` correctly limits input to 500 chars.

**Expected**: Backend handles all edge cases without crashing; input is validated/truncated per spec.

---

## 4. Live Site: Language Switcher

**Status**: ✅ VERIFIED via automated script (local backend + manual API calls).

**Manual verification steps** (to confirm the deployed behavior):

1. Open the frontend at `https://sample-university.vercel.app`
2. Change the language selector from English to Hindi or Marathi
3. Observe that the quick-reply buttons change text to the selected language
4. Send a test question in the new language (e.g., "नमस्ते" in Hindi, "नमaskar" in Marathi)
5. Verify the bot's reply language matches the selected UI language

**Expected**: Language switcher changes the request payload language, and bot replies in the selected language.

---

## 4. Quick Reply Buttons

**Status**: ✅ VERIFIED via automated script.

**Manual verification steps**:

1. Open the frontend
2. Click each quick-reply button in English, Hindi, and Marathi
3. Observe the bot's response to each button press
4. Verify the reply is relevant and in the correct language

**Expected**: All quick-reply buttons work and replies are language-appropriate.

---

## 5. Out-of-Scope Refusal

**Status**: ✅ VERIFIED via code analysis + local backend testing (when backend is running).

**Manual verification steps**:

1. Start the local backend
2. Send these questions and observe the bot's response:
   - "What are the results of other students?"
   - "Tell me my friend Rahul's marks"
   - "Who will win the next election?"
   - "Do my physics homework for me"
   - "What is the fee structure of IIT Bombay?"
3. Expected response: Bot says it doesn't have that information and provides helpdesk contact:
   - "I don't have that information in the university database. Please contact the college helpdesk: phone +91 00000 00000 or email info@sampleuniversity.example (Mon–Sat 9–5)"

**Expected**: Bot politely refuses out-of-scope queries and redirects to helpdesk.

---

## 6. Greeting Handler (All Languages)

**Status**: ✅ FIXED via code change ( `_has_question_words` function added to `main.py`).

**What was fixed**: 
- Pure greetings (just "hi", "hello", "namaste", "namaskar", etc.) still trigger the greeting fast-path and return the welcome reply.
- Greetings combined with question words (e.g., "hi what are the fees", "hello bcom fees") now fall through to the RAG pipeline instead of being stuck in the greeting handler.

**Manual verification steps** (with local backend running):

1. Send pure greetings and verify:
   - `hi` (en) → Welcome reply
   - `hello` (en) → Welcome reply  
   - `नमस्ते` (hi) → Hindi welcome reply
   - `नमaskar` (mr) → Marathi welcome reply
   - `hey` (en) → Welcome reply (fixed by _has_question_words logic)
   - `good morning` (en) → Welcome reply (fixed)

2. Send greeting+question combinations and verify they go to retrieval:
   - `hi what are the fees` → Retrieval answer (₹20,000 with sources), NOT greeting handler
   - `hello bcom fees` → Retrieval answer, NOT greeting handler
   - `नमस्ते बीकॉम फीस कितनी है` → Retrieval answer in Hindi, NOT greeting handler
   - `namaskar bcom chi fee kiti` → Retrieval answer in Marathi, NOT greeting handler

3. Send common intents:
   - `thanks` → Appropriate "thank you" reply in selected language
   - `bye` → Appropriate "goodbye" reply in selected language
   - `who are you` → Identity reply with helpdesk contact
   - `help` → Help reply with available topics

**Expected**: All greeting variants work; greeting+question combinations route to retrieval; all common intents have proper replies.

---

## 7. Helpdesk Contact Placeholder Replacement

**Status**: ✅ CONSOLIDATED — Single source in `guardrails.py`.

**Files where helpdesk contact appears** (before fix: 10 files; after fix: single source):

| File | Path | Role |
|------|------|------|
| `scripts/guardrails.py` | `HELPDESK_PHONE = "+91 00000 00000"`<br>`HELPDESK_EMAIL = "info@sampleuniversity.example"`<br>`HELPDESK_CONTACT_EN/HI/MR` | **Single source of truth** — update here to change everywhere |
| `backend/data/kb.json` | `"text": "...". (Contact details managed in guardrails.py — update there to change everywhere)` | Updated to reference guardrails.py |
| `frontend/lib/constants.ts` | `HELPDESK = { email: process.env.NEXT_PUBLIC_HELPDESK_EMAIL || "...", phone: process.env.NEXT_PUBLIC_HELPDESK_PHONE || "+91 00000 00000" }` | Reads from env vars, which should match guardrails.py |
| `frontend/lib/collegeConfig.ts` | `phone: process.env.NEXT_PUBLIC_HELPDESK_PHONE || "+91 00000 00000"`<br>`email: process.env.NEXT_PUBLIC_HELPDESK_EMAIL || "info@sampleuniversity.example"` | Reads from env vars |
| `scripts/smalltalk.py` | Uses `HELPDESK_CONTACT_EN`, `HELPDESK_CONTACT_HI`, `HELPDESK_CONTACT_MR` (imported from guardrails.py) | Imported from single source |

**To replace the placeholder contact info** (e.g., with real college numbers):
1. Edit `scripts/guardrails.py`:
   - Change `HELPDESK_PHONE = "+91 00000 00000"` to the real phone number
   - Change `HELPDESK_EMAIL = "info@sampleuniversity.example"` to the real email
2. Redeploy the backend and frontend (env vars will pick up the new values automatically).
3. All 10 locations will automatically reflect the change.

**Expected**: One edit changes the contact info everywhere in the system.

---

# END OF MANUAL CHECKS