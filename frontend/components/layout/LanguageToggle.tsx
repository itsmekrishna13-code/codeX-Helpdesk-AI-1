"use client";
import { useLanguage } from "@/context/LanguageContext";
import { LANGS } from "@/lib/i18n";
import { cn } from "@/lib/utils";

export function LanguageToggle() {
  const { lang, setLang, t } = useLanguage();
  return (
    <div role="group" aria-label={t("lang.label")} className="flex rounded-xl border border-line bg-surface p-0.5">
      {LANGS.map((l) => (
        <button
          key={l.code}
          onClick={() => setLang(l.code)}
          aria-pressed={lang === l.code}
          aria-label={l.label}
          lang={l.code}
          className={cn(
            "min-w-[2.5rem] rounded-[10px] px-2.5 py-1.5 text-sm font-medium transition-colors",
            lang === l.code ? "bg-brand text-on-brand" : "text-muted hover:text-ink",
          )}
        >
          {l.short}
        </button>
      ))}
    </div>
  );
}
