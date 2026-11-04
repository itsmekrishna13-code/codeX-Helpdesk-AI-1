"use client";
import { useEffect, useRef, useState } from "react";
import { ArrowDown } from "lucide-react";
import { useLanguage } from "@/context/LanguageContext";
import type { Message, Rating } from "@/types/chat";
import { SHORT_NAME } from "@/lib/constants";
import { BotAvatar } from "./BotAvatar";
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
    const now = new Date();
    const hour = now.getHours();
    const greet = hour < 12 ? t("chat.greetMorning") : hour < 17 ? t("chat.greetAfternoon") : t("chat.greetEvening");
    const time = now.toLocaleTimeString("en-IN", { hour: "numeric", minute: "2-digit", hour12: true }).toUpperCase();
    return (
      <div className="min-h-0 flex-1 overflow-y-auto px-4 py-5">
        <div className="mx-auto flex w-full max-w-3xl flex-col gap-1.5">
          <span className="w-fit rounded-md border border-line bg-surface px-2 py-0.5 text-xs text-muted">{t("chat.agent")} {time}</span>
          <div className="flex gap-3">
            <BotAvatar className="mt-0.5" />
            <p className="text-[0.97rem]">
              {greet} {t("chat.welcome").replace("{college}", SHORT_NAME)}
            </p>
          </div>
          <p className="pl-10 text-sm text-muted">{t("chat.emptyBody")}</p>
          <p className="mt-5 pl-10 text-xs font-medium text-muted">{t("hero.try")}</p>
          <QuickQuestions onPick={onAsk} className="mt-2 flex flex-wrap gap-2 pl-10" />
        </div>
      </div>
    );
  }

  const lastBot = [...messages].reverse().find((m) => m.role === "assistant")?.id;

  return (
    <div className="relative min-h-0 flex-1">
      <div ref={box} onScroll={onScroll} role="log" aria-live="polite" aria-busy={busy} className="h-full overflow-y-auto px-4 py-5">
        <div className="mx-auto flex w-full max-w-3xl flex-col gap-6">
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
