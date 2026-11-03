"use client";
import { useEffect, useRef, useState } from "react";
import { Check, Copy } from "lucide-react";
import { useLanguage } from "@/context/LanguageContext";
import { useToast } from "@/components/ui/Toast";

export function CopyButton({ text }: { text: string }) {
  const { t } = useLanguage();
  const { toast } = useToast();
  const [done, setDone] = useState(false);
  const timer = useRef<ReturnType<typeof setTimeout> | undefined>(undefined);
  useEffect(() => () => clearTimeout(timer.current), []);

  async function copy() {
    try {
      await navigator.clipboard.writeText(text);
      setDone(true);
      clearTimeout(timer.current);
      timer.current = setTimeout(() => setDone(false), 1500);
    } catch {
      toast(t("err.generic"), "error");
    }
  }
  return (
    <button onClick={copy} className="rounded-lg p-2 text-muted hover:bg-sunken hover:text-ink" aria-label={done ? t("chat.copied") : t("chat.copy")} title={t("chat.copy")}>
      {done ? <Check className="h-4 w-4 text-ok" /> : <Copy className="h-4 w-4" />}
    </button>
  );
}
