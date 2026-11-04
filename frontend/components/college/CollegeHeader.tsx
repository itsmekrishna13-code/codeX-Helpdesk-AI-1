"use client";
import Link from "next/link";
import { MessageCircle } from "lucide-react";
import { useWidget } from "@/components/chat/ChatWidget";
import { Logo } from "@/components/layout/Logo";
import { ThemeToggle } from "@/components/layout/ThemeToggle";
import { useLanguage } from "@/context/LanguageContext";
import { brand, type BrandLink } from "@/lib/brand";

const isExternal = (href: string) => /^https?:\/\//i.test(href);

function A({ link, className }: { link: BrandLink; className?: string }) {
  return isExternal(link.href) ? (
    <a href={link.href} target="_blank" rel="noopener noreferrer" className={className}>{link.label}</a>
  ) : (
    <Link href={link.href} className={className}>{link.label}</Link>
  );
}

/** Header for the college brand: utility bar (tagline, Faculty, Student, Apply Now) + sticky bar with the full name. */
export function CollegeHeader() {
  const { t } = useLanguage();
  const widget = useWidget();

  return (
    <>
      <div className="bg-brand text-xs text-on-brand">
        <div className="mx-auto flex h-9 max-w-7xl items-center justify-between gap-4 px-4">
          <span className="hidden opacity-90 sm:inline">{brand.tagline}</span>
          <ul className="ml-auto flex items-center gap-4 sm:gap-5">
            {brand.topLinks.map((l) => (
              <li key={l.href}><A link={l} className="hover:underline" /></li>
            ))}
            {brand.applyLink && (
              <li>
                <A link={brand.applyLink} className="rounded-full bg-accent px-3 py-1 font-semibold text-ink hover:opacity-90" />
              </li>
            )}
          </ul>
        </div>
      </div>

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
          <div className="ml-auto flex shrink-0 items-center gap-2">
            <button
              onClick={() => widget.open()}
              className="hidden h-10 items-center gap-2 rounded-full bg-brand px-4 text-sm font-semibold text-on-brand hover:opacity-90 sm:flex"
            >
              <MessageCircle className="h-4 w-4" aria-hidden />
              {t("nav.chat")}
            </button>
            <ThemeToggle />
          </div>
        </div>
      </header>
    </>
  );
}
