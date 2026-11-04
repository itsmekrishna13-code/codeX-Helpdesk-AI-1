# Voice input: `POST /api/v1/transcribe` (for Krishna)

Goal: the student taps the mic, speaks in **any** of English / Hindi / Marathi / Hinglish, and the text box fills with
what they said. No language is chosen by the student. Whisper on Groq detects the spoken language by itself
(when no `language` parameter is sent).

## Request
`multipart/form-data`, field **`file`** = audio recorded in the browser (webm/opus on Chrome, mp4 on Safari).
Typically 1-10 seconds, a few KB. Limit it to **5 MB**.

## Response 200
```json
{ "text": "SY ke fees kitni hai?", "language": "hindi" }
```
`language` is optional (whatever Whisper reports). The frontend only needs `text`.

## Errors
| Code | When |
|---|---|
| 400 | empty file or larger than 5 MB |
| 429 | rate limit (same 20 req/min as chat) |
| 502/503 | Groq failed (frontend shows "try again or type your question") |
| 404 | endpoint not deployed yet (frontend falls back to the browser recogniser) |

## Privacy
Do not store or log the audio. Do not log the transcript with any personal identifier.

## Groq call (OpenAI-compatible)
`POST https://api.groq.com/openai/v1/audio/transcriptions`, models `whisper-large-v3` or `whisper-large-v3-turbo`.
Leave `language` out so it is auto-detected. `response_format=verbose_json` also returns the detected language.

## Sketch for `main.py`
Needs `python-multipart` in `requirements.txt` (FastAPI file uploads).

```python
from fastapi import File, HTTPException, UploadFile
import httpx

GROQ_STT_URL = "https://api.groq.com/openai/v1/audio/transcriptions"
MAX_AUDIO_BYTES = 5 * 1024 * 1024


@app.post("/api/v1/transcribe")
async def transcribe(file: UploadFile = File(...)) -> dict:
    audio = await file.read()
    if not audio or len(audio) > MAX_AUDIO_BYTES:
        raise HTTPException(status_code=400, detail="Audio is empty or too large")

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(
            GROQ_STT_URL,
            headers={"Authorization": f"Bearer {settings.groq_api_key}"},
            files={"file": (file.filename or "voice.webm", audio, file.content_type or "audio/webm")},
            data={
                "model": "whisper-large-v3",
                "response_format": "verbose_json",
                "temperature": "0",
                # optional hint: biases spelling of Hinglish / college words
                "prompt": "Student helpdesk question in English, Hindi, Marathi or Hinglish, e.g. SY ke fees kitni hai?",
            },
        )
    if resp.status_code != 200:
        raise HTTPException(status_code=502, detail="Transcription failed")
    data = resp.json()
    return {"text": (data.get("text") or "").strip(), "language": data.get("language")}
```

Also add `python-multipart` to `requirements.txt`, and add this route to the rate limiter.

## Turning it on in the frontend
In `.env.local`: `NEXT_PUBLIC_TRANSCRIBE=true` (and `NEXT_PUBLIC_USE_MOCK=false`), then restart `npm run dev`.
If the endpoint is missing, the frontend tells the student once and falls back to the browser recogniser.
