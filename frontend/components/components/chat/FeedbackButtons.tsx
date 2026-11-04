"use client";
import { ThumbsDown, ThumbsUp } from "lucide-react";
import { useLanguage } from "@/context/LanguageContext";
import { cn } from "@/lib/utils";
import type { Rating } from "@/types/chat";

export function FeedbackButtons({ rating, onRate }: { rating?: Rating; onRate: (r: Rating) => void }) {
  const { t } = useLanguage();
  const base = "rounded-lg p-2 hover:bg-sunken";
  return (
    <div className="flex items-center">
      <button onClick={() => onRate("up")} disabled={Boolean(rating)} aria-pressed={rating === "up"} aria-label={t("chat.helpful")} title={t("chat.helpful")} className={cn(base, rating === "up" ? "text-ok" : "text-muted hover:text-ink")}>
        <ThumbsUp className="h-4 w-4" />
      </button>
      <button onClick={() => onRate("down")} disabled={Boolean(rating)} aria-pressed={rating === "down"} aria-label={t("chat.notHelpful")} title={t("chat.notHelpful")} className={cn(base, rating === "down" ? "text-danger" : "text-muted hover:text-ink")}>
        <ThumbsDown className="h-4 w-4" />
      </button>
      <span role="status" className="ml-1 text-xs text-muted">{rating ? t("chat.thanks") : ""}</span>
    </div>
  );
}
