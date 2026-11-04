"use client";
import { useEffect, useRef, useState } from "react";
import { ArrowDown } from "lucide-react";
import { useLanguage } from "@/context/LanguageContext";
import type { Message, Rating } from "@/types/chat";
import { MessageBubble } from "./MessageBubble";
import { QuickQuestions } from "./QuickQuestions";

interface Props {
  messages: Message[];
  busy: boolean;
  onRetry: () => void;
  onRate: (id: string, r: Rating) => void;
  onAsk: (q: string) => void;
}

export function MessageList({ messages, busy, onRetry, onRate, onAsk }: Props) {
  const { t } = useLanguage();
  const box = useRef<HTMLDivElement>(null);
  const stick = useRef(true);
  const [away, setAway] = useState(false);

  const toBottom = () => box.current?.scrollTo({ top: box.current.scrollHeight });

  // Auto-scroll only while the reader is already near the bottom, so they can scroll up mid-stream.
  useEffect(() => {
    if (messages[messages.length - 1]?.role === "user") stick.current = true;
    if (stick.current) toBottom();
  }, [messages]);

  function onScroll() {
    const el = box.current;
    if (!el) return;
    const near = el.scrollHeight - el.scrollTop - el.clientHeight < 120;
    stick.current = near;
    setAway(!near);
  }

  if (messages.length === 0) {
    return (
      <div className="flex flex-1 items-center overflow-y-auto px-4 py-8">
        <div className="mx-auto w-full max-w-2xl">
          <h2 className="text-2xl font-semibold tracking-tight">{t("chat.emptyTitle")}</h2>
          <p className="mb-5 mt-1 text-muted">{t("chat.emptyBody")}</p>
          <QuickQuestions onPick={onAsk} />
        </div>
      </div>
    );
  }

  const lastBot = [...messages].reverse().find((m) => m.role === "assistant")?.id;

  return (
    <div className="relative min-h-0 flex-1">
      <div ref={box} onScroll={onScroll} role="log" aria-live="polite" aria-busy={busy} className="h-full overflow-y-auto px-4 py-6">
        <div className="mx-auto flex w-full max-w-3xl flex-col gap-7">
          {messages.map((m) => (
            <MessageBubble key={m.id} message={m} showFollowUps={!busy && m.id === lastBot} onRetry={onRetry} onRate={onRate} onFollowUp={onAsk} />
          ))}
        </div>
      </div>
      {away && (
        <button onClick={() => { stick.current = true; toBottom(); }} aria-label="Scroll to latest" className="absolute bottom-3 left-1/2 flex h-9 w-9 -translate-x-1/2 items-center justify-center rounded-full border border-line bg-surface shadow">
          <ArrowDown className="h-4 w-4" />
        </button>
      )}
    </div>
  );
}
