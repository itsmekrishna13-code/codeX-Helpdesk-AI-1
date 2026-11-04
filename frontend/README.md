# Smart Student Helpdesk: Frontend

Next.js 16 (App Router, React 19) + Tailwind CSS. Multilingual (English, Hindi, Marathi) RAG chatbot UI for **Sample University**.

## Run

Requires **Node.js 20.9 or newer**.

```bash
npm install
cp .env.example .env.local     # NEXT_PUBLIC_USE_MOCK=true works with no backend
npm run dev                    # http://localhost:3000
npm run typecheck
npm run check:anon             # fails if any forbidden college identifier appears
```

Mock admin login: any non-empty token works while `NEXT_PUBLIC_USE_MOCK=true`.

## Backend contract

The source of truth is [`docs/API_CONTRACT.md`](docs/API_CONTRACT.md) (v1). How the UI uses it:

- **Chat:** sends the language selected in the toggle (`en`, `hi` or `mr`) so the answer comes back in that language. The backend must honour an explicit `language` instead of detecting it from the question.
- **Guardrail:** no explicit flag in v1, so a reply with empty `sources` and `confidence` 0.0 is shown as a notice (the backend's own message already contains the helpdesk contact).
- **Errors:** 429 shows a rate-limit message, 500/503 a clean server message, network failures a connection message.
- **Not in v1 yet (UI is ready, works without them):** `chat_log_id` in the chat response (needed to send feedback; until then thumbs up/down is stored locally), `follow_ups` (chips appear automatically if sent), SSE frame format for `/chat/stream` (assumed `{"type":"token","text"}` then `{"type":"done", ...}`; keep `NEXT_PUBLIC_STREAMING=false` until P4).
- **Open questions for the backend owner:** `GET /analytics` is marked admin-only but the Analytics page is public for judges; admin auth is assumed to be `Authorization: Bearer <ADMIN_SECRET>`; notices response shape (`[{id,title,link?,date,category}]`); upload fields `file` + `category`.

Admin calls go through Next route handlers (`app/api/admin/*`; route protection lives in `proxy.ts`, the Next.js 16 name for middleware) so the token lives in an httpOnly cookie. Set `API_URL_INTERNAL` if the server should reach the backend on a different URL than the browser.

## Structure and ownership

```
app/           pages (Pranav C)              components/chat/, hooks/useChat, lib/stream (Pranav B)
lib/api.ts, types/, tailwind.config.ts, mocks/  (shared, finalise first)
```

## Anonymity

The college is "Sample University" everywhere (`lib/constants.ts`). Keep logo, favicon, titles, meta tags and og-image generic. Run `npm run check:anon` before every push and before submission.
