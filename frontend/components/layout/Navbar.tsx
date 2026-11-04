"use client";
import Link from "next/link";
import { CollegeHeader } from "@/components/college/CollegeHeader";
import { useLanguage } from "@/context/LanguageContext";
import { brand } from "@/lib/brand";
import { Logo } from "./Logo";
import { ThemeToggle } from "./ThemeToggle";

export function Navbar() {
  const { t } = useLanguage();
  if (brand.mode === "college") return <CollegeHeader />;
  return (
    <header className="sticky top-0 z-40 border-b border-line bg-bg/90 backdrop-blur">
      <a href="#main" className="sr-only focus:not-sr-only focus:absolute focus:left-3 focus:top-3 focus:z-50 focus:rounded-lg focus:bg-brand focus:px-3 focus:py-2 focus:text-on-brand">
        {t("nav.skip")}
      </a>
      <div className="mx-auto flex h-16 max-w-6xl items-center gap-3 px-4">
        <Link href="/" className="flex items-center gap-2.5 font-semibold" aria-label={t("nav.home")}>
          <Logo />
          <span className="text-[0.95rem]">{t("app.name")}</span>
        </Link>
        <div className="ml-auto">
          <ThemeToggle />
        </div>
      </div>
    </header>
  );
}
