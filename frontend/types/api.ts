import type { Lang, Rating, Source } from "./chat";

export interface ChatRequest {
  message: string;
  language: "auto" | Lang; // "auto" = backend detects (contract v1)
  session_id: string;
}

export interface ChatResponse {
  answer: string;
  sources: Source[];
  language?: Lang | "hinglish";
  confidence?: number; // 0..1. 0.0 + empty sources = guardrail fallback ("data nahi mila")
  session_id?: string;
  // Fields the current backend (v0.1) returns instead:
  guardrail_passed?: boolean;
  category?: string | null;
  llm_provider?: string;
  // Not in contract v1 yet (UI uses them automatically if the backend adds them):
  follow_ups?: string[];
  chat_log_id?: string | number | null;
}

// SSE events from POST /api/v1/chat/stream  (each as `data: {json}\n\n`)
export type StreamEvent =
  | { type: "token"; text: string }
  | ({ type: "done" } & Partial<ChatResponse>)
  | { type: "error"; message?: string };

export interface FeedbackRequest {
  // The backend identifies the answer by session + question + answer; chat_log_id
  // is optional and, when present, links the rating to the exact logged answer.
  session_id: string;
  question: string;
  answer: string;
  rating: Rating;
  comment?: string;
  chat_log_id?: string | number | null;
}

export interface HealthResponse {
  status: string;
  supabase?: string;
  llm?: string;
}

export interface AdminStats {
  documents: number;
  chunks: number;
  last_indexed?: string | null;
  items?: { title: string; category?: string; version?: string | number; last_updated?: string }[];
}

export interface UploadResult {
  ok: boolean;
  chunks_added?: number;
  duplicate?: boolean;
}
