"use client";
import { useLanguage } from "@/context/LanguageContext";

export function FollowUpChips({ items, onPick }: { items: string[]; onPick: (q: string) => void }) {
  const { t } = useLanguage();
  if (!items.length) return null;
  return (
    <div className="mt-1">
      <p className="mb-2 text-xs text-muted">{t("chat.followUps")}</p>
      <div className="flex flex-wrap gap-2">
        {items.slice(0, 3).map((q) => (
          <button key={q} onClick={() => onPick(q)} className="rounded-full border border-line bg-surface px-3.5 py-1.5 text-left text-sm hover:border-brand hover:text-brand">
            {q}
          </button>
        ))}
      </div>
    </div>
  );
}
