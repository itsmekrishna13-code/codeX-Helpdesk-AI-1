// Every backend call lives here (frontend rule: "saari backend calls ek jagah").
import type { AdminStats, ChatRequest, ChatResponse, FeedbackRequest, HealthResponse, UploadResult } from "@/types/api";
import type { AnalyticsData, Notice } from "@/types/notice";
import { API_URL, USE_MOCK } from "./constants";
import { ApiError, codeFromStatus, toApiError } from "./errors";
import { mockAnalytics, mockChat, mockNotices } from "./mockApi";

async function request<T>(
  path: string,
  init: RequestInit = {},
  { timeoutMs = 20000, base = API_URL }: { timeoutMs?: number; base?: string } = {},
): Promise<T> {
  const ctrl = new AbortController();
  let timedOut = false;
  const timer = setTimeout(() => {
    timedOut = true;
    ctrl.abort();
  }, timeoutMs);
  const outer = init.signal;
  if (outer) {
    if (outer.aborted) ctrl.abort();
    else outer.addEventListener("abort", () => ctrl.abort(), { once: true });
  }
  try {
    const isForm = typeof FormData !== "undefined" && init.body instanceof FormData;
    const res = await fetch(`${base}${path}`, {
      ...init,
      signal: ctrl.signal,
      headers: { ...(isForm ? {} : { "Content-Type": "application/json" }), ...init.headers },
    });
    if (!res.ok) throw new ApiError(codeFromStatus(res.status), res.status);
    return (await res.json()) as T;
  } catch (e) {
    if (e instanceof ApiError) throw e;
    if (timedOut) throw new ApiError("timeout");
    throw toApiError(e);
  } finally {
    clearTimeout(timer);
  }
}

const json = (body: unknown): RequestInit => ({ method: "POST", body: JSON.stringify(body) });

export function sendChat(req: ChatRequest, signal?: AbortSignal): Promise<ChatResponse> {
  if (USE_MOCK) return mockChat(req, signal);
  // Backend v0.1 reads "question"; the contract names it "message". Sending both works with either version.
  const body = { question: req.message, message: req.message, language: req.language, session_id: req.session_id };
  return request<ChatResponse>("/api/v1/chat", { ...json(body), signal }, { timeoutMs: 60000 });
}

export function getNotices(): Promise<Notice[]> {
  if (USE_MOCK) return mockNotices();
  return request<Notice[] | { notices: Notice[] }>("/api/v1/notices")
    .then((d) => (Array.isArray(d) ? d : d.notices))
    .catch((e) => {
      if (e instanceof ApiError && e.code === "not_found") return []; // endpoint not built yet
      throw e;
    });
}

export function sendFeedback(req: FeedbackRequest): Promise<{ ok: boolean }> {
  if (USE_MOCK) return Promise.resolve({ ok: true });
  return request("/api/v1/feedback", json(req));
}

export function getAnalytics(): Promise<AnalyticsData> {
  if (USE_MOCK) return mockAnalytics();
  return request<AnalyticsData>("/api/v1/analytics");
}

export interface TranscribeResult {
  text: string;
  language?: string | null;
}

/** Whisper on the backend: audio in, text out. The spoken language is detected by the model. */
export function transcribeAudio(audio: Blob): Promise<TranscribeResult> {
  const form = new FormData();
  form.append("file", audio, audio.type.includes("mp4") ? "voice.m4a" : audio.type.includes("ogg") ? "voice.ogg" : "voice.webm");
  return request<TranscribeResult>("/api/v1/transcribe", { method: "POST", body: form }, { timeoutMs: 30000 });
}

export function getHealth(timeoutMs = 8000): Promise<HealthResponse> {
  if (USE_MOCK) return Promise.resolve({ status: "ok" });
  return request<HealthResponse>("/api/v1/health", {}, { timeoutMs });
}

// Admin calls go through our own Next.js proxy (/api/admin/*) so the admin token stays in an httpOnly cookie.
const ADMIN = { base: "" };
export const adminStats = () => request<AdminStats>("/api/admin/stats", {}, ADMIN);
export const adminReindex = () => request<{ ok: boolean }>("/api/admin/reindex", { method: "POST" }, { ...ADMIN, timeoutMs: 120000 });
export function adminUpload(file: File, category: string): Promise<UploadResult> {
  const form = new FormData();
  form.append("file", file);
  form.append("category", category);
  return request<UploadResult>("/api/admin/upload", { method: "POST", body: form }, { ...ADMIN, timeoutMs: 120000 });
}
export const adminLogin = (token: string) =>
  request<{ ok: boolean }>("/api/admin-session", json({ token }), ADMIN);
export const adminLogout = () => request<{ ok: boolean }>("/api/admin-session", { method: "DELETE" }, ADMIN);
