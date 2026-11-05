import { brand } from "./brand";

// Single place for project-wide constants. The name comes from lib/brand.ts: "Sample University" unless
// NEXT_PUBLIC_BRAND=college (see docs/BRANDING.md).
export const COLLEGE_NAME = brand.name;
export const SHORT_NAME = brand.shortName;
export const APP_NAME = "Smart Student Helpdesk";

export const API_URL = (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000").replace(/\/$/, "");
export const USE_MOCK = process.env.NEXT_PUBLIC_USE_MOCK === "true";

// Server-side speech-to-text (POST /api/v1/transcribe, Whisper) detects the spoken language by itself.
// Off until the backend endpoint exists; the browser recogniser is the fallback either way.
export const TRANSCRIBE_ENABLED = !USE_MOCK && process.env.NEXT_PUBLIC_TRANSCRIBE === "true";

export const MAX_INPUT_CHARS = 500; // must match backend MAX_INPUT_CHARS
export const MAX_CONVERSATIONS = 30;
// /chat/stream is Phase P4 in the contract. Keep false until it is live (mock mode always simulates it).
export const STREAMING_ENABLED = USE_MOCK || process.env.NEXT_PUBLIC_STREAMING === "true";
// Guardrail fallback = no sources and confidence below this (contract sends 0.0).
// The reply language follows the language the student writes in (backend detects it).
export const CHAT_LANGUAGE = "auto" as const;
export const FALLBACK_CONFIDENCE = 0.2;

export const HELPDESK = {
  // Single source of truth: values must match guardrails.py HELPDESK_PHONE / HELPDESK_EMAIL.
  // To change contact details, edit guardrails.py only — then redeploy.
  email: process.env.NEXT_PUBLIC_HELPDESK_EMAIL || "info@sampleuniversity.example",
  phone: process.env.NEXT_PUBLIC_HELPDESK_PHONE || "+91 00000 00000",
};

// Plan: show "Source: Fees Structure PDF", never the real URL. Keep false unless links are anonymised.
export const SHOW_SOURCE_LINKS = process.env.NEXT_PUBLIC_SHOW_SOURCE_LINKS === "true";

export const MAX_PDF_MB = 10;
// Values match the backend schema categories exactly (retrieval filters with category=eq.<value>).
export const ADMIN_CATEGORIES = [
  { value: "admission", label: "Admission" },
  { value: "fees", label: "Fees" },
  { value: "exam", label: "Exam" },
  { value: "timetable", label: "Timetable" },
  { value: "notices", label: "Notices" },
  { value: "events", label: "Events" },
  { value: "academics", label: "Academics" },
  { value: "general", label: "General" },
] as const;
