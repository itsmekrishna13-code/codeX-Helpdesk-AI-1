"use client";
import { ExternalLink, FileText } from "lucide-react";
import { useLanguage } from "@/context/LanguageContext";
import { SHOW_SOURCE_LINKS } from "@/lib/constants";
import { categoryLabel } from "@/lib/i18n";
import { redact } from "@/lib/redact";
import { safeHref } from "@/lib/sanitize";
import { formatDate } from "@/lib/utils";
import type { Source } from "@/types/chat";

/** One cited document. Shows the document name only, never a raw URL (links are off unless enabled). */
export function SourceCard({ source }: { source: Source }) {
  const { t, lang } = useLanguage();
  const href = SHOW_SOURCE_LINKS ? safeHref(source.link) : null;
  const category = source.category ? categoryLabel(source.category, lang) : null;
  const title = redact(source.title) || category || t("chat.sources");
  const meta = [
    redact(title) === category ? null : category,
    source.page ? `p. ${source.page}` : null,
    source.last_updated ? `${t("chat.updated")} ${formatDate(source.last_updated, lang)}` : null,
  ]
    .filter(Boolean)
    .join(" · ");

  const body = (
    <>
      <FileText className="mt-0.5 h-4 w-4 shrink-0 text-brand" aria-hidden />
      <span className="min-w-0 flex-1">
        <span className="block truncate text-sm font-medium">{title}</span>
        {meta && <span className="block truncate text-xs text-muted">{meta}</span>}
      </span>
      {href && <ExternalLink className="mt-0.5 h-3.5 w-3.5 shrink-0 text-muted" aria-hidden />}
    </>
  );
  const cls = "flex items-start gap-2.5 rounded-lg border border-line border-l-[3px] border-l-accent bg-surface px-3 py-2";

  return href ? (
    <a href={href} target="_blank" rel="noopener noreferrer" className={`${cls} hover:bg-sunken`} aria-label={`${t("chat.openSource")}: ${title}`}>
      {body}
    </a>
  ) : (
    <div className={cls}>{body}</div>
  );
}
