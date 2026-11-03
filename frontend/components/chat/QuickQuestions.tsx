"use client";
import { starterQuestions } from "@/lib/i18n";

export function QuickQuestions({ onPick, className }: { onPick: (q: string) => void; className?: string }) {
  return (
    <div className={className ?? "flex flex-wrap gap-2"}>
      {starterQuestions.map((q) => (
        <button key={q} onClick={() => onPick(q)} className="rounded-full border border-line bg-surface px-4 py-2 text-left text-sm hover:border-brand hover:text-brand">
          {q}
        </button>
      ))}
    </div>
  );
}
