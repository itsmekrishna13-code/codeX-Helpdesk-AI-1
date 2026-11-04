"use client";
import Link from "next/link";
import { useLanguage } from "@/context/LanguageContext";
import { brand, type BrandLink } from "@/lib/brand";
import { HELPDESK } from "@/lib/constants";

function A({ link }: { link: BrandLink }) {
  const external = /^https?:\/\//i.test(link.href);
  return external ? (
    <a href={link.href} target="_blank" rel="noopener noreferrer" className="hover:underline">{link.label}</a>
  ) : (
    <Link href={link.href} className="hover:underline">{link.label}</Link>
  );
}

export function CollegeFooter() {
  const { t } = useLanguage();
  const host = brand.site && brand.site.startsWith("http") ? new URL(brand.site).hostname : "";
  return (
    <footer id="footer" className="mt-20 bg-brand text-on-brand">
      <div className="flex h-1.5" aria-hidden>
        <span className="flex-1 bg-brand" />
        <span className="w-24 bg-accent sm:w-40" />
        <span className="w-12 bg-crimson sm:w-24" />
      </div>
      <div className="mx-auto max-w-7xl px-4 py-14">
        <div className="flex items-center gap-4">
          {brand.logo && (
            // eslint-disable-next-line @next/next/no-img-element
            <img src={brand.logo} alt="" width={136} height={186} className="h-16 w-auto rounded-sm" />
          )}
          <p className="text-lg font-bold">{brand.name}</p>
        </div>
        <div className="mt-8 grid gap-8 sm:grid-cols-2 lg:grid-cols-5">
          {brand.footerGroups.map((g) => (
            <div key={g.title}>
              <h2 className="font-semibold">{g.title}</h2>
              <ul className="mt-3 space-y-2 text-sm opacity-90">
                {g.links.map((l, i) => <li key={`${g.title}-${l.label}-${i}`}><A link={l} /></li>)}
              </ul>
            </div>
          ))}
          <div>
            <h2 className="font-semibold">{t("footer.helpdesk")}</h2>
            <ul className="mt-3 space-y-2 text-sm opacity-90">
              <li><a className="hover:underline" href={`mailto:${HELPDESK.email}`}>{HELPDESK.email}</a></li>
              <li><a className="hover:underline" href={`tel:${HELPDESK.phone.replace(/[^+\d]/g, "")}`}>{HELPDESK.phone}</a></li>
              <li><Link className="hover:underline" href="/how-it-works">{t("nav.how")}</Link></li>
              <li><Link className="hover:underline" href="/notices">{t("nav.notices")}</Link></li>
              <li><Link className="hover:underline" href="/analytics">{t("nav.analytics")}</Link></li>
              <li><Link className="hover:underline" href="/admin">{t("footer.admin")}</Link></li>
            </ul>
          </div>
        </div>

        <div className="mt-10 flex flex-wrap items-center justify-between gap-4 border-t border-on-brand/25 pt-6 text-sm">
          <ul className="flex flex-wrap gap-5">
            {brand.social.map((s, i) => <li key={`social-${s.label}-${i}`}><A link={s} /></li>)}
          </ul>
          <p className="max-w-xl opacity-80">
            {t("chat.disclaimer")} This helpdesk is a student-built assistant. Official information is on {host}.
          </p>
        </div>
      </div>
    </footer>
  );
}
