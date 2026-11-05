"use client";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { sendChat, sendFeedback } from "@/lib/api";
import { FALLBACK_CONFIDENCE, MAX_INPUT_CHARS, STREAMING_ENABLED } from "@/lib/constants";
import { isAborted, toApiError } from "@/lib/errors";
import { cleanInput } from "@/lib/sanitize";
import { normalizeSources } from "@/lib/sources";
import { loadConversations, saveConversations } from "@/lib/storage";
import { streamChat } from "@/lib/stream";
import { uid } from "@/lib/utils";
import { useLanguage } from "@/context/LanguageContext";
import { useSession } from "./useSession";
import type { ChatResponse } from "@/types/api";
import type { ChatStatus, Conversation, Message, Rating } from "@/types/chat";

const blank = (id: string): Conversation => ({ id, title: "", createdAt: Date.now(), updatedAt: Date.now(), messages: [] });

function finalize(m: Message, meta: Partial<ChatResponse>): Message {
  const sources = normalizeSources(meta.sources);
  return {
    ...m,
    pending: false,
    error: null,
    content: m.content || meta.answer || "",
    sources,
    confidence: meta.confidence,
    followUps: meta.follow_ups ?? [],
    chatLogId: meta.chat_log_id ?? null,
    // Guardrail answer = backend says so, or sources came back empty with no/zero confidence (contract v1).
    isFallback:
      meta.guardrail_passed === false ||
      (Array.isArray(meta.sources) && sources.length === 0 && (meta.confidence === undefined || meta.confidence < FALLBACK_CONFIDENCE)),
  };
}

export function useChat() {
  const { activeId, select, restore } = useSession();
  const { lang } = useLanguage();
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [ready, setReady] = useState(false);
  const [status, setStatus] = useState<ChatStatus>("idle");
  const abortRef = useRef<AbortController | null>(null);
  const busyRef = useRef(false);

  // Load saved chats once on the client.
  useEffect(() => {
    const saved = loadConversations();
    const id = restore(saved.map((c) => c.id));
    setConversations(saved.some((c) => c.id === id) ? saved : [blank(id), ...saved]);
    setReady(true);
  }, [restore]);

  // Persist (skipped while tokens are streaming to avoid writing on every word).
  useEffect(() => {
    if (ready && status === "idle") saveConversations(conversations);
  }, [conversations, status, ready]);

  const active = useMemo(() => conversations.find((c) => c.id === activeId), [conversations, activeId]);
  const messages = active?.messages ?? [];
  const history = useMemo(() => conversations.filter((c) => c.messages.length > 0).sort((a, b) => b.updatedAt - a.updatedAt), [conversations]);

  const patch = useCallback((convId: string, msgId: string, fn: (m: Message) => Message) => {
    setConversations((prev) =>
      prev.map((c) => (c.id !== convId ? c : { ...c, updatedAt: Date.now(), messages: c.messages.map((m) => (m.id === msgId ? fn(m) : m)) })),
    );
  }, []);

  const newChat = useCallback((): string => {
    const current = conversations.find((c) => c.id === activeId);
    if (current && current.messages.length === 0) return current.id;
    const id = uid();
    setConversations((prev) => [blank(id), ...prev]);
    select(id);
    return id;
  }, [conversations, activeId, select]);

  const send = useCallback(
    async (raw: string, convId: string = activeId) => {
      const text = cleanInput(raw, MAX_INPUT_CHARS);
      if (!text || busyRef.current || !convId) return;
      busyRef.current = true;

      const botId = uid();
      const user: Message = { id: uid(), role: "user", content: text, createdAt: Date.now() };
      const bot: Message = { id: botId, role: "assistant", content: "", createdAt: Date.now(), pending: true };
      setConversations((prev) => {
        const exists = prev.some((c) => c.id === convId);
        const base = exists ? prev : [blank(convId), ...prev];
        return base.map((c) =>
          c.id !== convId ? c : { ...c, title: c.title || text.slice(0, 48), updatedAt: Date.now(), messages: [...c.messages, user, bot] },
        );
      });
      setStatus("loading");

      const ctrl = new AbortController();
      abortRef.current = ctrl;
      const req = { message: text, language: lang, session_id: convId };
      let gotToken = false;

      try {
        const viaStream = async () =>
          streamChat(req, {
            signal: ctrl.signal,
            onToken: (tok) => {
              gotToken = true;
              setStatus("streaming");
              patch(convId, botId, (m) => ({ ...m, content: m.content + tok }));
            },
            onDone: (meta) => patch(convId, botId, (m) => finalize(m, meta)),
          });

        if (STREAMING_ENABLED) {
          try {
            await viaStream();
          } catch (e) {
            if (gotToken || isAborted(e)) throw e;
            // Stream endpoint unavailable before any text arrived: fall back to the plain endpoint.
            const res = await sendChat(req, ctrl.signal);
            patch(convId, botId, (m) => finalize(m, res));
          }
        } else {
          const res = await sendChat(req, ctrl.signal);
          patch(convId, botId, (m) => finalize(m, res));
        }
      } catch (e) {
        const err = toApiError(e);
        if (err.code === "aborted") {
          // User pressed Stop: keep whatever text arrived; drop the bubble if nothing did.
          setConversations((prev) =>
            prev.map((c) =>
              c.id !== convId
                ? c
                : { ...c, messages: c.messages.flatMap((m) => (m.id !== botId ? [m] : m.content ? [{ ...m, pending: false }] : [])) },
            ),
          );
        } else {
          patch(convId, botId, (m) => ({ ...m, pending: false, error: err.code }));
        }
      } finally {
        busyRef.current = false;
        abortRef.current = null;
        setStatus("idle");
      }
    },
    [activeId, patch],
  );

  const stop = useCallback(() => abortRef.current?.abort(), []);

  const retry = useCallback(() => {
    const list = conversations.find((c) => c.id === activeId)?.messages ?? [];
    const lastUser = [...list].reverse().find((m) => m.role === "user");
    if (!lastUser || busyRef.current) return;
    setConversations((prev) =>
      prev.map((c) => {
        if (c.id !== activeId) return c;
        const idx = c.messages.map((m) => m.id).lastIndexOf(lastUser.id);
        return { ...c, messages: c.messages.slice(0, idx) };
      }),
    );
    void send(lastUser.content, activeId);
  }, [conversations, activeId, send]);

  const rate = useCallback(
    (msgId: string, rating: Rating) => {
      const idx = messages.findIndex((m) => m.id === msgId);
      if (idx === -1) return;
      const msg = messages[idx];
      const question = [...messages.slice(0, idx)].reverse().find((m) => m.role === "user")?.content ?? "";
      patch(activeId, msgId, (m) => ({ ...m, rating }));
      // The backend stores session + question + answer (and uses chat_log_id when present).
      if (!question || !msg.content) return;
      void sendFeedback({
        session_id: activeId,
        question,
        answer: msg.content,
        rating,
        chat_log_id: msg.chatLogId ?? null,
      }).catch(() => undefined);
    },
    [messages, activeId, patch],
  );

  const open = useCallback((id: string) => select(id), [select]);

  const remove = useCallback(
    (id: string) => {
      const rest = conversations.filter((c) => c.id !== id);
      if (id !== activeId) return setConversations(rest);
      const nextId = uid();
      setConversations([blank(nextId), ...rest]);
      select(nextId);
    },
    [conversations, activeId, select],
  );

  return { ready, messages, history, activeId, status, busy: status !== "idle", send, stop, retry, rate, newChat, open, remove };
}
