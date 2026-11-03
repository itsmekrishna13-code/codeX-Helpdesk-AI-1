"use client";
import { useLanguage } from "@/context/LanguageContext";
import { categoryLabel } from "@/lib/i18n";
import { cn } from "@/lib/utils";

interface Props {
  categories: string[];
  value: string | null;
  onChange: (c: string | null) => void;
}

export function NoticeFilter({ categories, value, onChange }: Props) {
  const { t, lang } = useLanguage();
  const pill = (active: boolean) => cn("rounded-full border px-4 py-1.5 text-sm", active ? "border-brand bg-brand text-on-brand" : "border-line bg-surface hover:border-brand");
  return (
    <div className="flex flex-wrap gap-2" role="group" aria-label="Category">
      <button onClick={() => onChange(null)} aria-pressed={value === null} className={pill(value === null)}>{t("notices.all")}</button>
      {categories.map((c) => (
        <button key={c} onClick={() => onChange(c)} aria-pressed={value === c} className={pill(value === c)}>{categoryLabel(c, lang)}</button>
      ))}
    </div>
  );
}
