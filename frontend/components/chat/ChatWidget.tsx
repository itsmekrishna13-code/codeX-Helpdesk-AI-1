"use client";
import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import { usePathname } from "next/navigation";
import { MessageCircle } from "lucide-react";
import { useLanguage } from "@/context/LanguageContext";
import { cn } from "@/lib/utils";
import { ChatPanel } from "./ChatPanel";

interface WidgetCtx {
  open: (question?: string) => void;
  close: () => void;
  isOpen: boolean;
}
const Ctx = createContext<WidgetCtx | null>(null);

export function useWidget(): WidgetCtx {
  const c = useContext(Ctx);
  if (!c) throw new Error("WidgetProvider missing");
  return c;
}

/** Floating chat bubble + chat window on every page except /chat (full page) and /admin. */
export function WidgetProvider({ children }: { children: ReactNode }) {
  const { t } = useLanguage();
  const path = usePathname();
  const [isOpen, setOpen] = useState(false);
  const [mounted, setMounted] = useState(false); // keep the chat alive after the first open
  const [pending, setPending] = useState<string | null>(null);

  const open = useCallback((question?: string) => {
    setMounted(true);
    setOpen(true);
    if (question?.trim()) setPending(question.trim());
  }, []);
  const close = useCallback(() => setOpen(false), []);

  useEffect(() => {
    if (!isOpen) return;
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && setOpen(false);
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [isOpen]);

  const value = useMemo(() => ({ open, close, isOpen }), [open, close, isOpen]);
  const hidden = path === "/chat" || path.startsWith("/admin");

  return (
    <Ctx.Provider value={value}>
      {children}
      {!hidden && (
        <>
          {!isOpen && (
            <button
              onClick={() => open()}
              aria-label={t("chat.title")}
              className="fixed bottom-4 right-4 z-40 flex h-14 items-center gap-2 rounded-full bg-brand px-4 font-medium text-on-brand shadow-xl hover:opacity-90 sm:px-5"
            >
              <MessageCircle className="h-6 w-6" aria-hidden />
              <span className="hidden sm:inline">{t("nav.chat")}</span>
            </button>
          )}
          {mounted && (
            <div
              role="dialog"
              aria-label={t("chat.title")}
              className={cn(
                "fixed inset-0 z-50 flex-col overflow-hidden border-line bg-bg shadow-[0_20px_60px_-12px_rgba(0,0,0,0.35)] sm:inset-auto sm:bottom-4 sm:right-4 sm:h-[min(680px,calc(100dvh-2rem))] sm:w-[420px] sm:rounded-3xl sm:border",
                isOpen ? "flex" : "hidden",
              )}
            >
              <ChatPanel className="h-full" onClose={close} initialQuestion={pending} onInitialConsumed={() => setPending(null)} />
            </div>
          )}
        </>
      )}
    </Ctx.Provider>
  );
}
