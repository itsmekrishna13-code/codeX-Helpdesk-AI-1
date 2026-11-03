"use client";
import { ExternalLink } from "lucide-react";
import { useLanguage } from "@/context/LanguageContext";
import { Badge } from "@/components/ui/Badge";
import { categoryLabel } from "@/lib/i18n";
import { safeHref } from "@/lib/sanitize";
import { formatDate } from "@/lib/utils";
import type { Notice } from "@/types/notice";

export function NoticeCard({ notice }: { notice: Notice }) {
  const { t, lang } = useLanguage();
  const href = safeHref(notice.link);
  const title = (lang === "hi" && notice.title_hi) || (lang === "mr" && notice.title_mr) || notice.title;
  return (
    <li className="flex flex-col gap-3 rounded-2xl border border-line bg-surface p-4 sm:flex-row sm:items-center sm:justify-between">
      <div className="min-w-0">
        <div className="mb-1.5 flex flex-wrap items-center gap-2">
          <Badge tone="brand">{categoryLabel(notice.category, lang)}</Badge>
          <time dateTime={notice.date} className="text-xs text-muted">{formatDate(notice.date, lang)}</time>
        </div>
        <h2 className="font-medium">{title}</h2>
      </div>
      {href && (
        <a href={href} target="_blank" rel="noopener noreferrer" className="inline-flex shrink-0 items-center gap-1.5 text-sm font-medium text-brand underline underline-offset-4">
          {t("notices.open")}
          <ExternalLink className="h-3.5 w-3.5" aria-hidden />
        </a>
      )}
    </li>
  );
}
