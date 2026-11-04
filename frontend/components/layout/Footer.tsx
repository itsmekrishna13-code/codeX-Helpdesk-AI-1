"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { CollegeFooter } from "@/components/college/CollegeFooter";
import { useLanguage } from "@/context/LanguageContext";
import { brand } from "@/lib/brand";
import { COLLEGE_NAME, HELPDESK } from "@/lib/constants";

export function Footer() {
  const { t } = useLanguage();
  const path = usePathname();
  if (path === "/chat") return null; // chat uses the full screen height
  if (brand.mode === "college") return <CollegeFooter />;

  return (
    <footer className="mt-16 border-t border-line">
      <div className="mx-auto flex max-w-6xl flex-col gap-4 px-4 py-8 text-sm text-muted sm:flex-row sm:items-start sm:justify-between">
        <div>
          <p className="font-medium text-ink">{COLLEGE_NAME}</p>
          <p className="mt-1 max-w-md">{t("chat.disclaimer")}</p>
        </div>
        <div>
          <p className="font-medium text-ink">{t("footer.helpdesk")}</p>
          <p className="mt-1">
            <a className="underline underline-offset-2" href={`mailto:${HELPDESK.email}`}>{HELPDESK.email}</a>
          </p>
          <p>
            <a className="underline underline-offset-2" href={`tel:${HELPDESK.phone.replace(/[^+\d]/g, "")}`}>{HELPDESK.phone}</a>
          </p>
          <nav aria-label="More" className="mt-3 flex flex-wrap gap-x-4 gap-y-1">
            <Link href="/how-it-works" className="hover:text-ink">{t("nav.how")}</Link>
            <Link href="/notices" className="hover:text-ink">{t("nav.notices")}</Link>
            <Link href="/analytics" className="hover:text-ink">{t("nav.analytics")}</Link>
            <Link href="/admin" className="hover:text-ink">{t("footer.admin")}</Link>
          </nav>
        </div>
      </div>
    </footer>
  );
}
