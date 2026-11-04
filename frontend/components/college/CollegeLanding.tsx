"use client";
import { ArrowRight } from "lucide-react";
import { FinalAsk, FlowVisual, AskButton, features, steps, trust } from "@/components/home/Landing";
import { brand } from "@/lib/brand";
import { BannerCarousel } from "./BannerCarousel";

/** Section title with the gold underline used across the college site. */
function Heading({ title, body }: { title: string; body?: string }) {
  return (
    <div className="max-w-2xl">
      <h2 className="text-3xl font-bold leading-tight tracking-tight text-brand sm:text-4xl">{title}</h2>
      <span className="mt-3 block h-1 w-16 rounded bg-accent" aria-hidden />
      {body && <p className="mt-4 text-lg text-muted">{body}</p>}
    </div>
  );
}

export function CollegeLanding() {
  return (
    <>
      {brand.slides && brand.slides.length > 0 && <BannerCarousel slides={brand.slides} />}

      {/* Helpdesk hero */}
      <section className="mx-auto grid max-w-7xl items-center gap-12 px-4 pb-16 pt-14 lg:grid-cols-[1.15fr_0.85fr]">
        <div>
          {brand.tagline && <p className="mb-4 inline-block border-l-4 border-crimson pl-3 text-sm font-bold uppercase tracking-wide text-brand">{brand.tagline}</p>}
          <h1 className="text-4xl font-bold leading-[1.12] tracking-tight sm:text-5xl">{brand.heroTitle}</h1>
          <p className="mt-6 max-w-xl text-lg text-muted">{brand.heroBody}</p>
          <div className="mt-9 flex flex-wrap items-center gap-x-6 gap-y-4">
            <AskButton />
            {brand.applyLink && (
              <a href={brand.applyLink.href} target="_blank" rel="noopener noreferrer" className="inline-flex h-14 items-center rounded-full border-2 border-accent bg-accent px-7 font-bold text-ink hover:opacity-90">
                {brand.applyLink.label}
              </a>
            )}
          </div>
          <p className="mt-5 text-sm text-muted">Free to use. No sign-up. English, Hindi, Marathi and Hinglish.</p>
        </div>
        <FlowVisual />
      </section>

      {/* Facts */}
      {brand.facts.length > 0 && (
        <section className="bg-brand text-on-brand">
          <dl className="mx-auto grid max-w-7xl grid-cols-2 gap-6 px-4 py-9 md:grid-cols-4">
            {brand.facts.map((f) => (
              <div key={f.label} className="text-center">
                <dt className="sr-only">{f.label}</dt>
                <dd className="text-2xl font-black text-accent sm:text-4xl">{f.value}</dd>
                <dd className="mt-1 text-sm opacity-90" aria-hidden>{f.label}</dd>
              </div>
            ))}
          </dl>
        </section>
      )}

      {/* Overview with photo */}
      {brand.overview.length > 0 && (
        <section className="mx-auto grid max-w-7xl items-center gap-12 px-4 py-20 md:grid-cols-2">
          {brand.overviewImage && (
            // eslint-disable-next-line @next/next/no-img-element
            <img src={brand.overviewImage.src} alt={brand.overviewImage.alt} width={1024} height={700} loading="lazy" decoding="async" className="aspect-[3/2] w-full rounded-2xl object-cover shadow-lg" />
          )}
          <div>
            <Heading title={brand.overviewTitle ?? ""} />
            <div className="mt-6 space-y-4 text-lg text-muted">
              {brand.overview.map((p) => <p key={p}>{p}</p>)}
              {brand.site && (
                <a href={`${brand.site}/about-us/`} target="_blank" rel="noopener noreferrer" className="inline-flex items-center gap-1.5 text-base font-bold text-brand underline-offset-4 hover:underline">
                  Read more <ArrowRight className="h-4 w-4" aria-hidden />
                </a>
              )}
            </div>
          </div>
        </section>
      )}

      {/* Campus gallery */}
      {brand.gallery && brand.gallery.length > 0 && (
        <section className="bg-sunken">
          <div className="mx-auto max-w-7xl px-4 py-20">
            <Heading title="Life at the campus" />
            <ul className="mt-10 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
              {brand.gallery.map((g) => (
                <li key={g.src}>
                  <figure className="group relative overflow-hidden rounded-2xl bg-surface shadow-sm">
                    {/* eslint-disable-next-line @next/next/no-img-element */}
                    <img src={g.src} alt={g.alt} width={1024} height={700} loading="lazy" decoding="async" className="aspect-[3/2] w-full object-cover transition duration-500 group-hover:scale-105" />
                    <figcaption className="absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/75 to-transparent px-4 pb-3 pt-10 font-bold text-white">
                      {g.caption}
                    </figcaption>
                  </figure>
                </li>
              ))}
            </ul>
          </div>
        </section>
      )}

      {/* Helpdesk */}
      <section className="mx-auto max-w-7xl px-4 py-20">
        <Heading title="About the Smart Student Helpdesk" body="An AI assistant that answers from the college's official documents only." />
        <ul className="mt-10 grid gap-x-12 gap-y-8 md:grid-cols-2">
          {features.map(({ icon: Icon, title, body }) => (
            <li key={title} className="flex gap-4">
              <span className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-brand-soft text-brand"><Icon className="h-5 w-5" aria-hidden /></span>
              <div>
                <h3 className="font-bold">{title}</h3>
                <p className="mt-1 text-muted">{body}</p>
              </div>
            </li>
          ))}
        </ul>
      </section>

      {/* How an answer is made: boxed steps */}
      <section className="border-y border-line bg-surface">
        <div className="mx-auto max-w-7xl px-4 py-20">
          <Heading title="How an answer is made" />
          <ol className="mt-10 grid gap-px overflow-hidden rounded-2xl border-2 border-brand/30 bg-line shadow-sm md:grid-cols-4">
            {steps.map((s, i) => (
              <li key={s.title} className="border-t-4 border-crimson bg-bg p-6">
                <span className="flex h-11 w-11 items-center justify-center rounded-full bg-crimson text-sm font-bold text-white" aria-hidden>{i + 1}</span>
                <h3 className="mt-4 inline-block border-b-2 border-accent pb-1 font-bold">{s.title}</h3>
                <p className="mt-3 text-sm text-muted">{s.body}</p>
              </li>
            ))}
          </ol>
        </div>
      </section>

      {/* Trust: its own section with boxed cells */}
      <section className="bg-sunken">
        <div className="mx-auto max-w-7xl px-4 py-20">
          <Heading title="Built to be trusted with student questions" />
          <ul className="mt-10 grid gap-px overflow-hidden rounded-2xl border-2 border-brand/30 bg-line shadow-sm md:grid-cols-2">
            {trust.map(({ icon: Icon, title, body }) => (
              <li key={title} className="flex gap-4 bg-surface p-6">
                <span className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl border border-line bg-brand-soft text-brand"><Icon className="h-5 w-5" aria-hidden /></span>
                <div>
                  <h3 className="inline-block border-b-2 border-accent pb-1 font-bold">{title}</h3>
                  <p className="mt-3 text-muted">{body}</p>
                </div>
              </li>
            ))}
          </ul>
        </div>
      </section>

      {/* Final call to action */}
      <section className="mx-auto max-w-7xl px-4 py-16">
        <div className="flex flex-col items-start gap-6 rounded-3xl bg-brand px-8 py-12 text-on-brand md:flex-row md:items-center md:justify-between">
          <div className="max-w-xl">
            <h2 className="text-3xl font-bold leading-tight tracking-tight">Have a question about college? Just ask.</h2>
            <p className="mt-2 opacity-90">Answers in seconds, in your language, with the source shown.</p>
          </div>
          <FinalAsk />
        </div>
      </section>
    </>
  );
}
