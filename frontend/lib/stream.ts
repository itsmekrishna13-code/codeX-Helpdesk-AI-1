// Reads the SSE stream from POST /api/v1/chat/stream.
import type { ChatRequest, ChatResponse, StreamEvent } from "@/types/api";
import { API_URL, USE_MOCK } from "./constants";
import { ApiError, codeFromStatus, toApiError } from "./errors";
import { mockStream } from "./mockApi";

export interface StreamHandlers {
  onToken: (text: string) => void;
  onDone: (meta: Partial<ChatResponse>) => void;
  signal?: AbortSignal;
}

export async function streamChat(req: ChatRequest, { onToken, onDone, signal }: StreamHandlers): Promise<void> {
  let finished = false;
  const handle = (ev: StreamEvent) => {
    if (ev.type === "token") onToken(ev.text);
    else if (ev.type === "done") {
      finished = true;
      const { type: _t, ...meta } = ev;
      onDone(meta);
    } else if (ev.type === "error") throw new ApiError("server");
  };

  if (USE_MOCK) {
    await mockStream(req, handle, signal);
    return;
  }

  let res: Response;
  try {
    res = await fetch(`${API_URL}/api/v1/chat/stream`, {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "text/event-stream" },
      body: JSON.stringify(req),
      signal,
    });
  } catch (e) {
    throw toApiError(e);
  }
  if (!res.ok || !res.body) throw new ApiError(codeFromStatus(res.status), res.status);

  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  try {
    for (;;) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const events = buffer.split(/\r?\n\r?\n/);
      buffer = events.pop() ?? "";
      for (const raw of events) {
        const data = raw
          .split(/\r?\n/)
          .filter((l) => l.startsWith("data:"))
          .map((l) => l.slice(5).trimStart())
          .join("\n");
        if (!data || data === "[DONE]") continue;
        try {
          handle(JSON.parse(data) as StreamEvent);
        } catch (e) {
          if (e instanceof ApiError) throw e; // malformed JSON frames are skipped
        }
      }
    }
  } catch (e) {
    throw toApiError(e);
  }
  if (!finished) onDone({}); // server closed without a "done" frame; keep what we have
}
