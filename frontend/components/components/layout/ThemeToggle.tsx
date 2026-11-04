"use client";
import { Moon, Sun } from "lucide-react";
import { useLanguage } from "@/context/LanguageContext";
import { useTheme } from "@/hooks/useTheme";

export function ThemeToggle() {
  const { theme, toggle } = useTheme();
  const { t } = useLanguage();
  return (
    <button
      onClick={toggle}
      aria-label={theme === "dark" ? t("theme.light") : t("theme.dark")}
      className="flex h-10 w-10 items-center justify-center rounded-xl border border-line bg-surface text-ink hover:bg-sunken"
    >
      {theme === "dark" ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
    </button>
  );
}
