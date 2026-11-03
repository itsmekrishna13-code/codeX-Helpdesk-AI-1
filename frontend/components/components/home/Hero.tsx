"use client";
import dynamic from "next/dynamic";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useRef, useState, type FormEvent } from "react";
import { ArrowUp, FileCheck2, FileText, ShieldQuestion } from "lucide-react";
import { useLanguage } from "@/context/LanguageContext";
import { MAX_INPUT_CHARS } from "@/lib/constants";
import { quickQuestions } from "@/lib/i18n";

// Voice code is loaded only in the browser, and the button hides itself where speech input is unsupported.
const VoiceButton = dynamic(() => import("@/components/chat/VoiceButton"), { ssr: false });

export function Hero() {
  const { t, lang } = useLanguage();
  const router = useRouter();
  const [q, setQ] = useState("");
  const voiceBase = useRef("");

  const go = (text: string) => {
    const clean = text.trim();
    router.push(clean ? `/chat?q=${encodeURIComponent(clean)}` : "/chat");
  };
  const onSubmit = (e: FormEvent) => { e.preventDefault(); go(q); };

  const points = [
    { icon: FileText, title: t("pt1.title"), body: t("pt1.body") },
    { icon: FileCheck2, title: t("pt2.title"), body: t("pt2.body") },
    { icon: ShieldQuestion, title: t("pt3.title"), body: t("pt3.body") },
  ];

  return (
    <>
      <section className="mx-auto max-w-6xl px-4 pb-10 pt-12 sm:pt-20">
        <h1 className="max-w-3xl text-4xl font-bold leading-[1.15] tracking-tight sm:text-5xl">{t("hero.title")}</h1>
        <p className="mt-5 max-w-xl text-lg text-muted">{t("hero.sub")}</p>

        <form onSubmit={onSubmit} className="mt-8 flex max-w-2xl items-center gap-2 rounded-2xl border border-line bg-surface p-2 shadow-sm focus-within:border-brand focus-within:ring-2 focus-within:ring-brand/30">
          <input
            value={q}
            onChange={(e) => setQ(e.target.value.slice(0, MAX_INPUT_CHARS))}
            placeholder={t("hero.placeholder")}
            aria-label={t("hero.placeholder")}
            className="h-12 min-w-0 flex-1 bg-transparent px-3 text-base placeholder:text-muted focus:outline-none"
          />
          <VoiceButton
            onStart={() => { voiceBase.current = q; }}
            onTranscript={(text) => setQ(`${voiceBase.current} ${text}`.trim().slice(0, MAX_INPUT_CHARS))}
          />
          <button type="submit" className="flex h-12 items-center gap-2 rounded-xl bg-brand px-5 font-medium text-on-brand hover:opacity-90">
            <span className="hidden sm:inline">{t("hero.ask")}</span>
            <ArrowUp className="h-5 w-5 sm:hidden" aria-label={t("hero.ask")} />
          </button>
        </form>

        <div className="mt-6 max-w-3xl">
          <p className="mb-2 text-sm text-muted">{t("hero.try")}</p>
          <div className="flex flex-wrap gap-2">
            {quickQuestions[lang].slice(0, 4).map((s) => (
              <button key={s} onClick={() => go(s)} className="rounded-full border border-line bg-surface px-4 py-2 text-left text-sm hover:border-brand hover:text-brand">
                {s}
              </button>
            ))}
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-6xl px-4 py-10" aria-label="Highlights">
        <ul className="grid gap-px overflow-hidden rounded-2xl border border-line bg-line md:grid-cols-3">
          {points.map(({ icon: Icon, title, body }) => (
            <li key={title} className="bg-surface p-6">
              <Icon className="h-5 w-5 text-brand" aria-hidden />
              <h2 className="mt-3 font-semibold">{title}</h2>
              <p className="mt-1.5 text-sm text-muted">{body}</p>
            </li>
          ))}
        </ul>
        <Link href="/how-it-works" className="mt-6 inline-block text-sm font-medium text-brand underline underline-offset-4">
          {t("hero.how")}
        </Link>
      </section>
    </>
  );
}
