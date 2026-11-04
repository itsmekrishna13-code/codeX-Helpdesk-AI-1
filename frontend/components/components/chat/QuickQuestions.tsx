"use client";
import { useLanguage } from "@/context/LanguageContext";
import { quickQuestions } from "@/lib/i18n";

export function QuickQuestions({ onPick, className }: { onPick: (q: string) => void; className?: string }) {
  const { lang } = useLanguage();
  return (
    <div className={className ?? "flex flex-wrap gap-2"}>
      {quickQuestions[lang].map((q) => (
        <button key={q} onClick={() => onPick(q)} className="rounded-full border border-line bg-surface px-4 py-2 text-left text-sm hover:border-brand hover:text-brand">
          {q}
        </button>
      ))}
    </div>
  );
}
