import { useLanguage } from "@/context/LanguageContext";

export function TypingIndicator() {
  const { t } = useLanguage();
  return (
    <div className="flex items-center gap-2 text-sm text-muted" role="status">
      <span className="flex gap-1" aria-hidden>
        {[0, 1, 2].map((i) => (
          <span key={i} className="h-1.5 w-1.5 animate-dot rounded-full bg-brand" style={{ animationDelay: `${i * 0.16}s` }} />
        ))}
      </span>
      {t("chat.thinking")}
    </div>
  );
}
