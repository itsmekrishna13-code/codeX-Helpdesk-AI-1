"use client";
import { useEffect, useRef } from "react";
import { SquarePen, X } from "lucide-react";
import { useLanguage } from "@/context/LanguageContext";
import { useChat } from "@/hooks/useChat";
import { useOnlineStatus } from "@/hooks/useOnlineStatus";
import { BotAvatar } from "./BotAvatar";
import { Skeleton } from "@/components/ui/Skeleton";
import { cn } from "@/lib/utils";
import { ChatInput } from "./ChatInput";
import { MessageList } from "./MessageList";

interface Props {
  onClose?: () => void;
  initialQuestion?: string | null;
  onInitialConsumed?: () => void;
  className?: string;
}

export function ChatPanel({ onClose, initialQuestion, onInitialConsumed, className }: Props) {
  const { t } = useLanguage();
  const online = useOnlineStatus();
  const chat = useChat();
  const started = useRef<string | null>(null);

  // A question handed in from the landing page starts a fresh conversation.
  useEffect(() => {
    if (!initialQuestion) {
      started.current = null;
      return;
    }
    if (!chat.ready || started.current === initialQuestion) return;
    started.current = initialQuestion;
    const id = chat.newChat();
    void chat.send(initialQuestion, id);
    onInitialConsumed?.();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [initialQuestion, chat.ready]);

  const iconBtn = "flex h-9 w-9 items-center justify-center rounded-lg text-muted hover:bg-sunken hover:text-ink";

  return (
    <div className={cn("flex min-h-0 flex-col bg-bg", className)}>
      <header className="relative flex items-center justify-center px-4 pb-2 pt-4">
        <div className="flex items-center gap-2.5 rounded-full bg-surface py-1.5 pl-1.5 pr-5 shadow-md">
          <span className="relative">
            <BotAvatar className="h-10 w-10" />
            <span className="absolute -right-0.5 -top-0.5 h-3 w-3 rounded-full border-2 border-surface bg-ok" aria-hidden />
          </span>
          <span className="font-semibold">{t("chat.agent")}</span>
        </div>
        <div className="absolute right-3 top-4 flex gap-0.5">
          <button onClick={() => chat.newChat()} className={iconBtn} aria-label={t("chat.new")} title={t("chat.new")}>
            <SquarePen className="h-4 w-4" />
          </button>
          {onClose && (
            <button onClick={onClose} className={iconBtn} aria-label={t("common.close")} title={t("common.close")}>
              <X className="h-5 w-5" />
            </button>
          )}
        </div>
      </header>

      {!chat.ready ? (
        <div className="flex-1 space-y-3 px-4 py-6" aria-busy>
          <Skeleton className="h-6 w-1/2" />
          <Skeleton className="h-4 w-2/3" />
        </div>
      ) : (
        <MessageList messages={chat.messages} busy={chat.busy} onRetry={chat.retry} onRate={chat.rate} onAsk={(q) => void chat.send(q)} />
      )}

      <div className="safe-bottom bg-bg px-4 pt-2">
        <ChatInput onSend={(text) => void chat.send(text)} onStop={chat.stop} busy={chat.busy} offline={!online} />
        <p className="px-2 text-center text-[11px] text-muted">{t("chat.disclaimer")}</p>
      </div>
    </div>
  );
}
