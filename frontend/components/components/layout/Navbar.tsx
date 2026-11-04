"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";
import { Menu, X } from "lucide-react";
import { useLanguage } from "@/context/LanguageContext";
import type { TKey } from "@/lib/i18n";
import { cn } from "@/lib/utils";
import { Logo } from "./Logo";
import { LanguageToggle } from "./LanguageToggle";
import { ThemeToggle } from "./ThemeToggle";

const LINKS: { href: string; key: TKey }[] = [
  { href: "/chat", key: "nav.chat" },
  { href: "/notices", key: "nav.notices" },
  { href: "/how-it-works", key: "nav.how" },
  { href: "/analytics", key: "nav.analytics" },
];

export function Navbar() {
  const { t } = useLanguage();
  const path = usePathname();
  const [open, setOpen] = useState(false);

  const link = (href: string, key: TKey, mobile = false) => {
    const active = path === href || path.startsWith(href + "/");
    return (
      <Link
        key={href}
        href={href}
        onClick={() => setOpen(false)}
        aria-current={active ? "page" : undefined}
        className={cn(
          "rounded-lg px-3 py-2 text-sm font-medium transition-colors",
          mobile && "block py-3 text-base",
          active ? "bg-brand-soft text-brand" : "text-muted hover:bg-sunken hover:text-ink",
        )}
      >
        {t(key)}
      </Link>
    );
  };

  return (
    <header className="sticky top-0 z-40 border-b border-line bg-bg/90 backdrop-blur">
      <a href="#main" className="sr-only focus:not-sr-only focus:absolute focus:left-3 focus:top-3 focus:z-50 focus:rounded-lg focus:bg-brand focus:px-3 focus:py-2 focus:text-on-brand">
        {t("nav.skip")}
      </a>
      <div className="mx-auto flex h-16 max-w-6xl items-center gap-3 px-4">
        <Link href="/" className="flex items-center gap-2.5 font-semibold" aria-label={t("nav.home")}>
          <Logo />
          <span className="hidden text-[0.95rem] sm:block">{t("app.name")}</span>
        </Link>
        <nav className="ml-4 hidden items-center gap-1 md:flex" aria-label="Main">
          {LINKS.map((l) => link(l.href, l.key))}
        </nav>
        <div className="ml-auto flex items-center gap-2">
          <LanguageToggle />
          <ThemeToggle />
          <button
            className="flex h-10 w-10 items-center justify-center rounded-xl border border-line bg-surface md:hidden"
            onClick={() => setOpen((o) => !o)}
            aria-expanded={open}
            aria-controls="mobile-nav"
            aria-label={t("nav.menu")}
          >
            {open ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
          </button>
        </div>
      </div>
      {open && (
        <nav id="mobile-nav" className="border-t border-line bg-bg px-4 py-2 md:hidden" aria-label="Main">
          {link("/", "nav.home", true)}
          {LINKS.map((l) => link(l.href, l.key, true))}
        </nav>
      )}
    </header>
  );
}
