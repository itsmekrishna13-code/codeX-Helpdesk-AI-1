import type { Conversation } from "@/types/chat";
import { MAX_CONVERSATIONS } from "./constants";

export const KEYS = {
  conversations: "ssh.conversations.v1",
  active: "ssh.active.v1",
  lang: "ssh.lang",
  theme: "ssh.theme",
} as const;

export function readRaw(key: string): string | null {
  try {
    return typeof window === "undefined" ? null : window.localStorage.getItem(key);
  } catch {
    return null;
  }
}

export function writeRaw(key: string, value: string): void {
  try {
    window.localStorage.setItem(key, value);
  } catch {
    /* storage full or blocked (private mode): chat still works, history just isn't saved */
  }
}

export function loadConversations(): Conversation[] {
  const raw = readRaw(KEYS.conversations);
  if (!raw) return [];
  try {
    const data = JSON.parse(raw);
    if (!Array.isArray(data)) return [];
    return data.filter((c) => c && typeof c.id === "string" && Array.isArray(c.messages));
  } catch {
    return [];
  }
}

export function saveConversations(list: Conversation[]): void {
  const clean = list
    .filter((c) => c.messages.length > 0)
    .slice(0, MAX_CONVERSATIONS)
    .map((c) => ({ ...c, messages: c.messages.map((m) => ({ ...m, pending: false })) }));
  writeRaw(KEYS.conversations, JSON.stringify(clean));
}
