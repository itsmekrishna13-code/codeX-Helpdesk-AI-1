"use client";
import { useEffect, useRef, type ReactNode } from "react";
import { X } from "lucide-react";
import { useLanguage } from "@/context/LanguageContext";
import { cn } from "@/lib/utils";

interface Props {
  open: boolean;
  onClose: () => void;
  title: string;
  placement?: "center" | "left";
  children: ReactNode;
}

export function Modal({ open, onClose, title, placement = "center", children }: Props) {
  const { t } = useLanguage();
  const panel = useRef<HTMLDivElement>(null);
  const closeRef = useRef(onClose);
  closeRef.current = onClose;

  useEffect(() => {
    if (!open) return;
    const prev = document.activeElement as HTMLElement | null;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") closeRef.current();
      if (e.key === "Tab" && panel.current) {
        const f = panel.current.querySelectorAll<HTMLElement>('button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])');
        if (!f.length) return;
        const first = f[0], last = f[f.length - 1];
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
      }
    };
    document.addEventListener("keydown", onKey);
    document.body.style.overflow = "hidden";
    panel.current?.focus();
    return () => {
      document.removeEventListener("keydown", onKey);
      document.body.style.overflow = "";
      prev?.focus?.();
    };
  }, [open]);

  if (!open) return null;
  const left = placement === "left";
  return (
    <div className={cn("fixed inset-0 z-50 flex", left ? "justify-start" : "items-center justify-center p-4")}>
      <div className="absolute inset-0 bg-ink/40" onClick={onClose} aria-hidden />
      <div
        ref={panel}
        role="dialog"
        aria-modal="true"
        aria-label={title}
        tabIndex={-1}
        className={cn(
          "relative flex flex-col bg-surface outline-none",
          left ? "h-full w-[85%] max-w-xs animate-sheet" : "w-full max-w-md animate-pop rounded-2xl border border-line p-5",
        )}
      >
        {!left && <h2 className="mb-3 pr-8 text-lg font-semibold">{title}</h2>}
        <button onClick={onClose} aria-label={t("common.close")} className="absolute right-3 top-3 z-10 rounded-lg p-2 text-muted hover:bg-sunken">
          <X className="h-4 w-4" />
        </button>
        {children}
      </div>
    </div>
  );
}
