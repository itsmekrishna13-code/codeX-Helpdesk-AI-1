"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useLanguage } from "@/context/LanguageContext";
import { COLLEGE_NAME, HELPDESK } from "@/lib/constants";

export function Footer() {
  const { t } = useLanguage();
  const path = usePathname();
  if (path === "/chat") return null; // chat uses the full screen height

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
          <Link href="/admin" className="mt-2 inline-block hover:text-ink">{t("footer.admin")}</Link>
        </div>
      </div>
    </footer>
  );
}
