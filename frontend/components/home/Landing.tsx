"use client";
import Link from "next/link";
import {
  ArrowRight, Building2, CalendarDays, ClipboardList, FileCheck2, FileText, GraduationCap, Languages,
  Lock, Megaphone, MessageCircle, RefreshCw, ServerCog, ShieldCheck, ShieldQuestion, TrendingUp, Wallet,
} from "lucide-react";
import { useWidget } from "@/components/chat/ChatWidget";
import { BotAvatar } from "@/components/chat/BotAvatar";
import { COLLEGE_NAME } from "@/lib/constants";

const problems = [
  { title: "Information is scattered", body: "Admission rules, fee tables and exam notices sit across many web pages and PDFs, and notices change every day." },
  { title: "The helpdesk queue", body: "Students wait in line to ask the same questions again and again, and staff time goes into repeating answers." },
  { title: "Language gets in the way", body: "Official documents are mostly in English, while many students think and ask in Hindi or Marathi." },
];

export const features = [
  { icon: FileText, title: "Answers from official documents only", body: "The assistant reads the college's own prospectus, fee structure, circulars and notices. It does not browse the open internet or invent details." },
  { icon: FileCheck2, title: "A source with every answer", body: "Each answer lists the document it came from and when that document was last updated, so you can check it yourself." },
  { icon: ShieldQuestion, title: "Honest when it doesn't know", body: "If the documents don't cover your question, you get a clear message with the helpdesk contact instead of a wrong answer." },
  { icon: Languages, title: "Replies in your language", body: "Ask in English, Hindi, Marathi or Hinglish and the reply comes back in the language you wrote in. You can also speak your question." },
  { icon: RefreshCw, title: "Always up to date", body: "Staff upload new notices and PDFs, and the assistant starts answering from them straight away." },
];

const topics = [
  { icon: GraduationCap, title: "Admissions", body: "Eligibility, process, required documents and important dates." },
  { icon: Wallet, title: "Fees", body: "Fee structure by programme, payment details and deadlines." },
  { icon: ClipboardList, title: "Exams", body: "Exam rules, admit cards, results and examination circulars." },
  { icon: CalendarDays, title: "Timetable and calendar", body: "Class and exam schedules and the academic calendar." },
  { icon: Megaphone, title: "Notices and events", body: "Latest circulars, announcements and college events." },
  { icon: Building2, title: "Departments and campus life", body: "Programmes, scholarships, placement cell and student rules." },
];

export const steps = [
  { title: "You ask", body: "Type or speak your question in your own language." },
  { title: "It finds the right documents", body: "The question is matched against the college's official documents." },
  { title: "It answers with sources", body: "The reply is written from those documents and lists them." },
  { title: "It says so when unsure", body: "No matching document means no guess, only the helpdesk contact." },
];

export const trust = [
  { icon: Lock, title: "No personal data stored", body: "IDs, phone numbers and Aadhaar numbers are blocked and never saved or logged." },
  { icon: ShieldCheck, title: "Protected against misuse", body: "Rate limits, input checks and protection against prompt tricks keep the service safe." },
  { icon: ServerCog, title: "Built to stay available", body: "If the main AI provider fails, a backup provider takes over automatically." },
  { icon: TrendingUp, title: "Quality is measured", body: "Answers are tested on real student questions, and thumbs up or down shows where to improve." },
];

export function AskButton({ className = "" }: { className?: string }) {
  const widget = useWidget();
  return (
    <button
      onClick={() => widget.open()}
      className={`inline-flex h-14 items-center gap-2.5 rounded-full bg-brand px-8 text-base font-semibold text-on-brand shadow-lg shadow-brand/25 transition hover:opacity-90 ${className}`}
    >
      <MessageCircle className="h-5 w-5" aria-hidden />
      Ask now
    </button>
  );
}

export function FlowVisual() {
  return (
    <div className="rounded-3xl border border-line bg-surface p-6 shadow-sm" aria-label="How a question becomes an answer" role="img">
      <div className="flex items-start gap-4">
        <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-brand-soft text-brand"><FileText className="h-5 w-5" aria-hidden /></span>
        <div>
          <p className="font-semibold">Official documents</p>
          <div className="mt-2 flex flex-wrap gap-1.5">
            {["Prospectus", "Fee structure", "Circulars", "Notices", "Calendars"].map((d) => (
              <span key={d} className="rounded-full bg-sunken px-2.5 py-0.5 text-xs text-muted">{d}</span>
            ))}
          </div>
        </div>
      </div>
      <div className="ml-5 h-6 border-l-2 border-dashed border-line" aria-hidden />
      <div className="flex items-start gap-4">
        <BotAvatar className="h-10 w-10" />
        <div>
          <p className="font-semibold">Helpdesk AI</p>
          <p className="mt-1 text-sm text-muted">Finds the relevant passages for the question and writes the answer from them.</p>
        </div>
      </div>
      <div className="ml-5 h-6 border-l-2 border-dashed border-line" aria-hidden />
      <div className="flex items-start gap-4">
        <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-accent-soft text-ink"><FileCheck2 className="h-5 w-5" aria-hidden /></span>
        <div>
          <p className="font-semibold">Answer with its source</p>
          <p className="mt-1 text-sm text-muted">Document name, category and last-updated date appear with every answer.</p>
        </div>
      </div>
    </div>
  );
}

export function SectionHead({ title, body }: { title: string; body?: string }) {
  return (
    <div className="max-w-2xl">
      <h2 className="text-3xl font-bold leading-tight tracking-tight sm:text-4xl">{title}</h2>
      {body && <p className="mt-3 text-lg text-muted">{body}</p>}
    </div>
  );
}

export function Landing() {
  return (
    <>
      {/* Hero */}
      <section className="mx-auto grid max-w-6xl items-center gap-12 px-4 pb-16 pt-12 sm:pt-20 lg:grid-cols-[1.15fr_0.85fr]">
        <div>
          <h1 className="text-4xl font-bold leading-[1.12] tracking-tight sm:text-5xl lg:text-[3.4rem]">
            Your college helpdesk, available around the clock.
          </h1>
          <p className="mt-6 max-w-xl text-lg text-muted">
            Smart Student Helpdesk is an AI assistant for {COLLEGE_NAME}. It answers questions about admissions, fees, exams, timetables, notices and events using only the college&apos;s official documents, shows the source of every answer, and says so when it doesn&apos;t know.
          </p>
          <div className="mt-9 flex flex-wrap items-center gap-x-6 gap-y-4">
            <AskButton />
            <Link href="/how-it-works" className="inline-flex items-center gap-1.5 font-medium text-brand underline-offset-4 hover:underline">
              See how it works <ArrowRight className="h-4 w-4" aria-hidden />
            </Link>
          </div>
          <p className="mt-5 text-sm text-muted">Free to use. No sign-up. English, Hindi, Marathi and Hinglish.</p>
        </div>
        <FlowVisual />
      </section>

      {/* Problem */}
      <section className="border-y border-line bg-surface">
        <div className="mx-auto max-w-6xl px-4 py-16">
          <SectionHead title="Finding a simple answer shouldn't take a day." body="Students lose time searching for information that already exists. That is the problem this helpdesk solves." />
          <dl className="mt-10 grid gap-8 md:grid-cols-3">
            {problems.map((p, i) => (
              <div key={p.title} className="border-t-2 border-accent pt-4">
                <dt className="text-sm font-semibold text-muted">0{i + 1}</dt>
                <dd className="mt-1 text-xl font-semibold">{p.title}</dd>
                <dd className="mt-2 text-muted">{p.body}</dd>
              </div>
            ))}
          </dl>
        </div>
      </section>

      {/* What it does */}
      <section className="mx-auto max-w-6xl px-4 py-20">
        <SectionHead title="An assistant that sticks to the facts." body="It is a ready-made language model connected to the college's own documents, with rules that keep its answers honest." />
        <ul className="mt-10 divide-y divide-line overflow-hidden rounded-2xl border border-line bg-surface shadow-sm">
          {features.map(({ icon: Icon, title, body }) => (
            <li key={title} className="grid md:grid-cols-[2fr_3fr]">
              <h3 className="flex items-center gap-3 p-5 pb-2 text-lg font-semibold md:border-r md:border-line md:p-6">
                <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border border-line bg-brand-soft text-brand">
                  <Icon className="h-5 w-5" aria-hidden />
                </span>
                {title}
              </h3>
              <p className="px-5 pb-5 text-muted md:flex md:items-center md:p-6">{body}</p>
            </li>
          ))}
        </ul>
      </section>

      {/* Topics */}
      <section className="bg-sunken">
        <div className="mx-auto max-w-6xl px-4 py-20">
          <SectionHead title="What the helpdesk covers" body="Everything students ask the college office most often, in one place." />
          <div className="mt-10 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {topics.map(({ icon: Icon, title, body }) => (
              <div key={title} className="rounded-2xl border border-line bg-surface p-5">
                <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-brand-soft text-brand"><Icon className="h-5 w-5" aria-hidden /></span>
                <h3 className="mt-4 font-semibold">{title}</h3>
                <p className="mt-1 text-sm text-muted">{body}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How it works */}
      <section className="mx-auto max-w-6xl px-4 py-20">
        <SectionHead title="How an answer is made" />
        <ol className="mt-10 grid gap-8 md:grid-cols-4">
          {steps.map((s, i) => (
            <li key={s.title} className="relative">
              <span className="flex h-10 w-10 items-center justify-center rounded-full bg-brand text-sm font-semibold text-on-brand" aria-hidden>{i + 1}</span>
              {i < steps.length - 1 && <span className="absolute left-12 right-4 top-5 hidden border-t-2 border-dashed border-line md:block" aria-hidden />}
              <h3 className="mt-4 font-semibold">{s.title}</h3>
              <p className="mt-1 text-sm text-muted">{s.body}</p>
            </li>
          ))}
        </ol>
        <Link href="/how-it-works" className="mt-8 inline-flex items-center gap-1.5 font-medium text-brand underline-offset-4 hover:underline">
          Read the full explanation <ArrowRight className="h-4 w-4" aria-hidden />
        </Link>
      </section>

      {/* Trust */}
      <section className="border-y border-line bg-surface">
        <div className="mx-auto max-w-6xl px-4 py-20">
          <SectionHead title="Built to be trusted with student questions." />
          <div className="mt-10 grid gap-x-12 gap-y-8 md:grid-cols-2">
            {trust.map(({ icon: Icon, title, body }) => (
              <div key={title} className="flex gap-4">
                <Icon className="mt-1 h-5 w-5 shrink-0 text-brand" aria-hidden />
                <div>
                  <h3 className="font-semibold">{title}</h3>
                  <p className="mt-1 text-muted">{body}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Final call to action */}
      <section className="mx-auto max-w-6xl px-4 py-20">
        <div className="flex flex-col items-start gap-6 rounded-3xl bg-brand px-8 py-12 text-on-brand md:flex-row md:items-center md:justify-between">
          <div className="max-w-xl">
            <h2 className="text-3xl font-bold leading-tight tracking-tight">Have a question about college? Just ask.</h2>
            <p className="mt-2 opacity-90">The helpdesk answers in seconds, in your language, and shows where the answer came from.</p>
          </div>
          <FinalAsk />
        </div>
      </section>
    </>
  );
}

export function FinalAsk() {
  const widget = useWidget();
  return (
    <button
      onClick={() => widget.open()}
      className="inline-flex h-14 shrink-0 items-center gap-2.5 rounded-full bg-surface px-8 text-base font-semibold text-ink shadow-lg transition hover:opacity-90"
    >
      <MessageCircle className="h-5 w-5 text-brand" aria-hidden />
      Ask now
    </button>
  );
}
