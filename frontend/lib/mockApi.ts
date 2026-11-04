// Fake backend so the frontend works before the API is deployed (NEXT_PUBLIC_USE_MOCK=true).
import chatData from "@/mocks/chat.json";
import noticesData from "@/mocks/notices.json";
import analyticsData from "@/mocks/analytics.json";
import type { ChatRequest, ChatResponse, StreamEvent } from "@/types/api";
import type { AnalyticsData, Notice } from "@/types/notice";
import type { Source } from "@/types/chat";
import { ApiError } from "./errors";
import { detectLanguage, isHinglish } from "./lang";

interface MockEntry {
  keywords: string[];
  answer: string;
  answers?: { hi?: string; mr?: string; hinglish?: string };
  sources: Source[];
  confidence: number;
}
const entries = chatData as unknown as MockEntry[];

function wait(ms: number, signal?: AbortSignal): Promise<void> {
  return new Promise((resolve, reject) => {
    if (signal?.aborted) return reject(new ApiError("aborted"));
    const timer = setTimeout(resolve, ms);
    signal?.addEventListener(
      "abort",
      () => {
        clearTimeout(timer);
        reject(new ApiError("aborted"));
      },
      { once: true },
    );
  });
}

const FALLBACK = {
  en: "I don't have this information. Please contact the helpdesk: hello@example.edu",
  hi: "यह जानकारी मेरे पास नहीं है। कृपया हेल्पडेस्क से संपर्क करें: hello@example.edu",
  mr: "ही माहिती माझ्याकडे नाही. कृपया हेल्पडेस्कशी संपर्क साधा: hello@example.edu",
} as const;

export function mockAnswer(req: ChatRequest): ChatResponse {
  const q = req.message.toLowerCase();
  const hit = entries.find((e) => e.keywords.some((k) => q.includes(k.toLowerCase())));
  const language = req.language === "auto" ? detectLanguage(req.message) : req.language;
  const hinglish = req.language === "auto" && isHinglish(req.message);
  if (!hit) {
    // Guardrail case from the contract: HTTP 200, empty sources, confidence 0.0, contact inside the answer
    return {
      answer: hinglish ? "Ye info mere paas nahi hai. Helpdesk se contact karo: hello@example.edu" : FALLBACK[language],
      sources: [],
      language,
      confidence: 0.0,
      session_id: req.session_id,
    };
  }
  const text = (hinglish && hit.answers?.hinglish) || (language !== "en" && hit.answers?.[language]) || hit.answer;
  return { answer: text, sources: hit.sources, language, confidence: hit.confidence, session_id: req.session_id };
}

export async function mockChat(req: ChatRequest, signal?: AbortSignal): Promise<ChatResponse> {
  await wait(900, signal);
  return mockAnswer(req);
}

export async function mockStream(
  req: ChatRequest,
  onEvent: (e: StreamEvent) => void,
  signal?: AbortSignal,
): Promise<void> {
  await wait(700, signal);
  const res = mockAnswer(req);
  const parts = res.answer.match(/\S+\s*|\n+/g) ?? [res.answer];
  for (const part of parts) {
    await wait(28, signal);
    onEvent({ type: "token", text: part });
  }
  const { answer: _answer, ...meta } = res;
  onEvent({ type: "done", ...meta });
}

export async function mockNotices(): Promise<Notice[]> {
  await wait(500);
  return noticesData as unknown as Notice[];
}

export async function mockAnalytics(): Promise<AnalyticsData> {
  await wait(500);
  return analyticsData as unknown as AnalyticsData;
}
