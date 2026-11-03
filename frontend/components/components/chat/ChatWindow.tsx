"use client";
import { useEffect, useRef, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { History } from "lucide-react";
import { useLanguage } from "@/context/LanguageContext";
import { useChat } from "@/hooks/useChat";
import { useOnlineStatus } from "@/hooks/useOnlineStatus";
import { Modal } from "@/components/ui/Modal";
import { Skeleton } from "@/components/ui/Skeleton";
import { ChatHistorySidebar } from "./ChatHistorySidebar";
import { ChatInput } from "./ChatInput";
import { MessageList } from "./MessageList";
import { NewChatButton } from "./NewChatButton";

export function ChatWindow() {
  const { t } = useLanguage();
  const online = useOnlineStatus();
  const router = useRouter();
  const params = useSearchParams();
  const chat = useChat();
  const [drawer, setDrawer] = useState(false);
  const started = useRef(false);

  // /chat?q=... (from the landing page or a demo chip) starts a fresh conversation with that question.
  useEffect(() => {
    const q = params.get("q");
    if (!q || !chat.ready || started.current) return;
    started.current = true;
    const id = chat.newChat();
    router.replace("/chat");
    void chat.send(q, id);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [chat.ready, params]);

  const sidebar = (afterPick?: () => void) => (
    <ChatHistorySidebar
      items={chat.history}
      activeId={chat.activeId}
      onOpen={(id) => { chat.open(id); afterPick?.(); }}
      onDelete={chat.remove}
      onNew={() => { chat.newChat(); afterPick?.(); }}
    />
  );

  if (!chat.ready) {
    return (
      <div className="mx-auto h-[calc(100dvh-4rem)] max-w-3xl space-y-4 px-4 py-8" aria-busy>
        <Skeleton className="h-8 w-1/2" />
        <Skeleton className="h-4 w-2/3" />
        <Skeleton className="h-10 w-full" />
      </div>
    );
  }

  return (
    <div className="flex h-[calc(100dvh-4rem)]">
      <aside className="hidden w-72 shrink-0 border-r border-line bg-surface md:block">{sidebar()}</aside>

      <Modal open={drawer} onClose={() => setDrawer(false)} title={t("chat.history")} placement="left">
        <div className="min-h-0 flex-1 pt-8">{sidebar(() => setDrawer(false))}</div>
      </Modal>

      <section className="flex min-w-0 flex-1 flex-col" aria-label={t("chat.title")}>
        <div className="flex items-center justify-between border-b border-line px-4 py-2 md:hidden">
          <button onClick={() => setDrawer(true)} className="flex items-center gap-2 rounded-lg px-2 py-2 text-sm" aria-label={t("chat.openHistory")}>
            <History className="h-4 w-4" aria-hidden />
            {t("chat.history")}
          </button>
          <NewChatButton onClick={() => chat.newChat()} />
        </div>

        <MessageList messages={chat.messages} busy={chat.busy} onRetry={chat.retry} onRate={chat.rate} onAsk={(q) => void chat.send(q)} />

        <div className="safe-bottom border-t border-line bg-bg px-3 pt-3">
          <div className="mx-auto max-w-3xl">
            <ChatInput onSend={(text) => void chat.send(text)} onStop={chat.stop} busy={chat.busy} offline={!online} />
            <p className="px-2 pt-0.5 text-center text-xs text-muted">{t("chat.disclaimer")}</p>
          </div>
        </div>
      </section>
    </div>
  );
}
