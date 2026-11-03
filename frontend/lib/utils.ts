import clsx, { type ClassValue } from "clsx";
import type { Lang } from "@/types/chat";

export const cn = (...inputs: ClassValue[]) => clsx(inputs);

export function uid(): string {
  if (typeof crypto !== "undefined" && "randomUUID" in crypto) return crypto.randomUUID();
  return `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 10)}`;
}

const LOCALES: Record<Lang, string> = { en: "en-IN", hi: "hi-IN", mr: "mr-IN" };

export function formatDate(iso: string, lang: Lang): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  try {
    return new Intl.DateTimeFormat(LOCALES[lang], { day: "numeric", month: "short", year: "numeric" }).format(d);
  } catch {
    return iso;
  }
}

export const sleep = (ms: number) => new Promise<void>((r) => setTimeout(r, ms));
