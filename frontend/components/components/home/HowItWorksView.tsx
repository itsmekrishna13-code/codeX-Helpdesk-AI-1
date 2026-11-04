"use client";
import Link from "next/link";
import { useLanguage } from "@/context/LanguageContext";
import { COLLEGE_NAME } from "@/lib/constants";
import { howItWorks } from "@/lib/howItWorks";

export function HowItWorksView() {
  const { t, lang } = useLanguage();
  const c = howItWorks[lang];
  return (
    <div className="mx-auto max-w-3xl px-4 py-12">
      <h1 className="text-3xl font-bold tracking-tight">{t("nav.how")}</h1>
      <p className="mb-10 mt-2 max-w-xl text-muted">{c.intro.replace("{college}", COLLEGE_NAME)}</p>

      <ol className="relative space-y-8 border-l-2 border-line pl-8">
        {c.steps.map((s, i) => (
          <li key={s.title} className="relative">
            <span className="absolute -left-[2.9rem] flex h-8 w-8 items-center justify-center rounded-full bg-brand text-sm font-semibold text-on-brand" aria-hidden>{i + 1}</span>
            <h2 className="font-semibold">{s.title}</h2>
            <p className="mt-1 text-muted">{s.body}</p>
          </li>
        ))}
      </ol>

      <h2 className="mb-4 mt-14 text-xl font-semibold">{c.safeguardsTitle}</h2>
      <dl className="divide-y divide-line rounded-2xl border border-line bg-surface">
        {c.safeguards.map(([k, v]) => (
          <div key={k} className="px-5 py-4">
            <dt className="font-medium">{k}</dt>
            <dd className="mt-0.5 text-sm text-muted">{v}</dd>
          </div>
        ))}
      </dl>

      <div className="mt-10 flex gap-4 text-sm font-medium">
        <Link href="/chat" className="text-brand underline underline-offset-4">{c.tryLink}</Link>
        <Link href="/analytics" className="text-brand underline underline-offset-4">{c.numbersLink}</Link>
      </div>
    </div>
  );
}
