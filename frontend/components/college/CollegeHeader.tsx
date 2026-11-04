"use client";
import Link from "next/link";
import { Logo } from "@/components/layout/Logo";
import { useLanguage } from "@/context/LanguageContext";
import { brand } from "@/lib/brand";

const isExternal = (href: string) => /^https?:\/\//i.test(href);


/** Header for the college brand: utility bar (tagline, Faculty, Student, Apply Now) + sticky bar with the full name. */
export function CollegeHeader() {
  const { t } = useLanguage();

  return (
    <header className="sticky top-0 z-40 border-b border-line bg-surface/95 backdrop-blur">
        <a href="#main" className="sr-only focus:not-sr-only focus:absolute focus:left-3 focus:top-3 focus:z-50 focus:rounded-lg focus:bg-brand focus:px-3 focus:py-2 focus:text-on-brand">
          {t("nav.skip")}
        </a>
        <div className="mx-auto flex min-h-16 max-w-7xl items-center gap-3 px-4 py-2">
          <Link href="/" className="flex min-w-0 items-center gap-3" aria-label={t("nav.home")}>
            {brand.logo ? (
              // eslint-disable-next-line @next/next/no-img-element
              <img src={brand.logo} alt="" width={136} height={186} className="h-12 w-auto shrink-0 rounded-sm" />
            ) : (
              <Logo className="h-10 w-10 shrink-0" />
            )}
            <span className="min-w-0 leading-tight">
              <span className="hidden text-lg font-bold sm:block">{brand.name}</span>
              <span className="block text-base font-bold sm:hidden">{brand.shortName}</span>
              <span className="block text-xs text-muted">{t("app.name")}</span>
            </span>
          </Link>
          <div className="ml-auto flex shrink-0 items-center gap-2" />
        </div>
      </header>
  );
}
