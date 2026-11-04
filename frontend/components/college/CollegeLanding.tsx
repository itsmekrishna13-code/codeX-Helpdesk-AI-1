"use client";
import { Playfair_Display, Poppins } from "next/font/google";
import Image from "next/image";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { ArrowRight, BookOpen, CalendarDays, ChevronDown, FileText, GraduationCap, Library, Newspaper, Trophy, Users, Award, Wifi, Home, Bus, Heart, Utensils, Monitor, X } from "lucide-react";
import { collegeConfig as C } from "@/lib/collegeConfig";
import { useWidget } from "@/components/chat/ChatWidget";

const serif = Playfair_Display({ subsets: ["latin"], variable: "--font-serif", display: "swap", weight: ["400", "600", "700", "800"] });
const sans = Poppins({ subsets: ["latin"], variable: "--font-college", display: "swap", weight: ["300", "400", "500", "600", "700"] });

// ---------- helpers ----------
function useReveal() {
  const ref = useRef<HTMLDivElement>(null);
  const [visible, setVisible] = useState(false);
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const obs = new IntersectionObserver(([e]) => { if (e.isIntersecting) { setVisible(true); obs.disconnect(); } }, { threshold: 0.15 });
    obs.observe(el);
    return () => obs.disconnect();
  }, []);
  return { ref, visible };
}

function Reveal({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  const { ref, visible } = useReveal();
  return <div ref={ref} className={`transition-all duration-700 ${visible ? "opacity-100 translate-y-0" : "opacity-0 translate-y-6"} ${className}`}>{children}</div>;
}

function CountUp({ value, suffix }: { value: number; suffix: string }) {
  const ref = useRef<HTMLSpanElement>(null);
  const [n, setN] = useState(0);
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    let started = false;
    const obs = new IntersectionObserver(([e]) => {
      if (e.isIntersecting && !started) {
        started = true;
        const start = performance.now();
        const dur = 2000;
        const tick = (now: number) => {
          const t = Math.min(1, (now - start) / dur);
          const eased = 1 - Math.pow(1 - t, 3);
          setN(Math.round(value * eased));
          if (t < 1) requestAnimationFrame(tick);
        };
        requestAnimationFrame(tick);
        obs.disconnect();
      }
    }, { threshold: 0.3 });
    obs.observe(el);
    return () => obs.disconnect();
  }, [value]);
  return <span ref={ref}>{n}{suffix}</span>;
}

const ICONS: Record<string, any> = { Library, Monitor, Wifi, Trophy, Utensils, Home, Bus, Heart, GraduationCap, FileText, CalendarDays, BookOpen, Newspaper };

function Icon({ name, className }: { name: string; className?: string }) {
  const Cmp = ICONS[name] ?? BookOpen;
  return <Cmp className={className} aria-hidden />;
}

// ---------- sections ----------
function TopBar() {
  return (
    <div className="bg-[#0B2447] text-xs text-white">
      <div className="mx-auto flex max-w-[1200px] items-center justify-between gap-3 px-4 py-2">
        <div className="flex flex-wrap items-center gap-4 opacity-95">
          <span>Phone: {C.phone}</span>
          <span>Email: {C.email}</span>
          <span>Hours: {C.officeHours}</span>
        </div>
        <div className="flex items-center gap-3">
          <div className="hidden gap-2 sm:flex">
            <button className="hover:text-[#D4A017]">Facebook</button>
            <button className="hover:text-[#D4A017]">Instagram</button>
            <button className="hover:text-[#D4A017]">YouTube</button>
            <button className="hover:text-[#D4A017]">LinkedIn</button>
          </div>
          <div className="flex gap-1 border-l border-white/30 pl-3">
            <button className="px-1 font-semibold text-[#D4A017]">EN</button>
            <button className="px-1 opacity-80 hover:opacity-100">HI</button>
            <button className="px-1 opacity-80 hover:opacity-100">MR</button>
          </div>
        </div>
      </div>
    </div>
  );
}

function Header() {
  const [open, setOpen] = useState(false);
  const [scrolled, setScrolled] = useState(false);
  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 10);
    window.addEventListener("scroll", onScroll);
    return () => window.removeEventListener("scroll", onScroll);
  }, []);
  return (
    <header className={`sticky top-0 z-40 bg-white transition-shadow ${scrolled ? "shadow-md" : ""}`}>
      <div className="mx-auto flex max-w-[1200px] items-center gap-4 px-4 py-3">
        <a href="#hero" className="flex items-center gap-3">
          <img src={C.logo} alt={C.name} className="h-12 w-12 rounded-full object-cover ring-2 ring-[#D4A017] shadow" />
          <div className="leading-tight">
            <div className="font-serif text-lg font-bold text-[#0B2447]">{C.shortName}</div>
            <div className="text-xs text-[#475569]">{C.tagline}</div>
          </div>
        </a>
        <nav className="ml-auto hidden items-center gap-1 lg:flex">
          {C.nav.map((l) => (
            <a key={l.label} href={l.href} className="rounded-md px-3 py-2 text-sm font-medium text-[#1a2332] hover:bg-[#F4F6FA] hover:text-[#0B2447]">{l.label}</a>
          ))}
          <a href="#admission" className="ml-3 inline-flex h-10 items-center rounded-md bg-[#D4A017] px-5 text-sm font-semibold text-[#0B2447] hover:opacity-90">Apply for Admission</a>
        </nav>
        <button onClick={() => setOpen(true)} className="ml-auto rounded-md border border-[#cbd5e1] px-3 py-2 text-sm lg:hidden" aria-label="Open menu">☰</button>
      </div>
      {open && (
        <div className="fixed inset-0 z-50 bg-black/40 lg:hidden" onClick={() => setOpen(false)}>
          <div className="absolute right-0 top-0 h-full w-72 bg-white p-6 shadow-xl" onClick={(e) => e.stopPropagation()}>
            <button onClick={() => setOpen(false)} className="mb-4 text-xl">✕</button>
            <nav className="flex flex-col gap-1">
              {C.nav.map((l) => (
                <a key={l.label} href={l.href} onClick={() => setOpen(false)} className="rounded-md px-3 py-2 text-sm font-medium hover:bg-[#F4F6FA]">{l.label}</a>
              ))}
            </nav>
          </div>
        </div>
      )}
    </header>
  );
}

function Marquee({ items, reverse = false }: { items: string[]; reverse?: boolean }) {
  const doubled = [...items, ...items];
  return (
    <div className="overflow-hidden">
      <div className={`flex gap-4 ${reverse ? "animate-marquee-reverse" : "animate-marquee"} whitespace-nowrap`}>
        {doubled.map((it, i) => (
          <span key={i} className="inline-flex items-center gap-2 rounded-full border border-[#cbd5e1] bg-white px-4 py-2 text-sm">{it}</span>
        ))}
      </div>
    </div>
  );
}

function HeroSlider() {
  const [i, setI] = useState(0);
  useEffect(() => {
    const t = setInterval(() => setI((x) => (x + 1) % C.slides.length), 5000);
    return () => clearInterval(t);
  }, []);
  const slide = C.slides[i];
  const widget = useWidget();
  return (
    <section id="hero" className="relative h-[520px] w-full overflow-hidden sm:h-[600px]">
      <Image src={slide.src} alt={slide.alt} fill priority sizes="100vw" className="object-cover animate-kenburns" />
      <div className="absolute inset-0 bg-gradient-to-r from-[#0B2447]/85 via-[#0B2447]/50 to-transparent" />
      <div className="relative mx-auto flex h-full max-w-[1200px] items-center px-4">
        <div className="max-w-2xl text-white">
          <p className="mb-3 text-sm font-semibold uppercase tracking-widest text-[#D4A017]">{C.tagline}</p>
          <h1 className="font-serif text-4xl font-bold leading-tight sm:text-5xl md:text-6xl">{slide.title}</h1>
          <p className="mt-4 text-lg opacity-95 sm:text-xl">{slide.sub}</p>
          <div className="mt-8 flex flex-wrap gap-3">
            <a href="#admission" className="inline-flex h-12 items-center gap-2 rounded-md bg-[#D4A017] px-6 font-semibold text-[#0B2447] hover:opacity-90">Apply for Admission</a>
            <button onClick={() => widget.open()} className="inline-flex h-12 items-center gap-2 rounded-md border-2 border-white px-6 font-semibold text-white hover:bg-white/10">Ask Helpdesk</button>
          </div>
        </div>
      </div>
      <div className="absolute bottom-4 left-1/2 flex -translate-x-1/2 gap-2">
        {C.slides.map((_, idx) => (
          <button key={idx} onClick={() => setI(idx)} className={`h-2.5 w-2.5 rounded-full ${idx === i ? "bg-[#D4A017]" : "bg-white/50"}`} aria-label={`Slide ${idx + 1}`} />
        ))}
      </div>
    </section>
  );
}

function InfoCards() {
  const items = [
    { title: "Admissions Open", icon: "GraduationCap", href: "#admission" },
    { title: "Download Prospectus", icon: "FileText", href: "#" },
    { title: "Fee Structure", icon: "FileText", href: "#fees" },
    { title: "Exam Timetable", icon: "CalendarDays", href: "#notices" },
    { title: "Academic Calendar", icon: "BookOpen", href: "#notices" },
    { title: "Results", icon: "Trophy", href: "#notices" },
  ];
  return (
    <section className="-mt-10 relative z-10 mx-auto max-w-[1200px] px-4">
      <div className="grid grid-cols-2 gap-3 rounded-2xl bg-white p-4 shadow-lg sm:grid-cols-3 lg:grid-cols-6">
        {items.map((it) => (
          <a key={it.title} href={it.href} className="flex flex-col items-center gap-2 rounded-xl px-2 py-4 text-center hover:bg-[#F4F6FA] hover:-translate-y-1 transition">
            <Icon name={it.icon} className="h-7 w-7 text-[#0B2447]" />
            <span className="text-sm font-semibold text-[#0B2447]">{it.title}</span>
          </a>
        ))}
      </div>
    </section>
  );
}

function About() {
  const [expanded, setExpanded] = useState(false);
  return (
    <section id="about" className="scroll-mt-24 mx-auto max-w-[1200px] px-4 py-20">
      <Reveal>
        <div className="grid gap-10 md:grid-cols-2">
          <div className="relative">
            <div className="relative h-80 overflow-hidden rounded-2xl shadow-lg sm:h-96">
              <Image src={C.overviewImage.src} alt={C.overviewImage.alt} fill sizes="(max-width:768px) 100vw, 50vw" className="object-cover" />
            </div>
            <div className="absolute -bottom-4 -right-4 rounded-xl bg-[#D4A017] px-5 py-3 font-bold text-[#0B2447] shadow-lg">Since {C.established}</div>
          </div>
          <div>
            <h2 className="font-serif text-3xl font-bold text-[#0B2447] sm:text-4xl">About the College</h2>
            <span className="mt-3 block h-1 w-16 rounded bg-[#D4A017]" />
            <div className="mt-5 space-y-4 text-[#475569]">
              {C.overview.map((p) => <p key={p}>{p}</p>)}
              {expanded && <p className="text-[#475569]">Our campus is equipped with modern classrooms, well-stocked libraries, advanced laboratories and sports facilities. We focus on holistic development, industry readiness and lifelong learning.</p>}
            </div>
            <button onClick={() => setExpanded(!expanded)} className="mt-5 inline-flex items-center gap-1.5 font-semibold text-[#0B2447] hover:underline">
              {expanded ? "Read less" : "Read more"} <ArrowRight className={`h-4 w-4 transition-transform ${expanded ? "rotate-90" : ""}`} />
            </button>
            <div className="mt-8 grid grid-cols-2 gap-3 sm:grid-cols-4">
              {C.values.map((v) => (
                <div key={v} className="rounded-lg border border-[#cbd5e1] bg-[#F4F6FA] px-3 py-2 text-center text-sm font-semibold text-[#0B2447]">{v}</div>
              ))}
            </div>
            <div className="mt-8 rounded-xl border border-[#cbd5e1] bg-white p-5 shadow-sm">
              <div className="flex items-center gap-4">
                <div className="h-14 w-14 rounded-full bg-[#0B2447] text-white flex items-center justify-center font-bold">AB</div>
                <div>
                  <div className="font-semibold text-[#0B2447]">{C.principal.name}</div>
                  <div className="text-sm text-[#475569]">{C.principal.title}</div>
                </div>
              </div>
              <p className="mt-3 text-sm text-[#475569] italic">"{C.principal.message}"</p>
            </div>
          </div>
        </div>
        <div className="mt-12 grid gap-6 md:grid-cols-3">
          {[
            { t: "Vision", b: "To be a centre of excellence in higher education, nurturing talent and building responsible citizens." },
            { t: "Mission", b: "To provide quality education, foster research and innovation, and develop industry-ready graduates." },
            { t: "Values", b: C.values.join(", ") },
          ].map((x) => (
            <div key={x.t} className="rounded-xl border border-[#cbd5e1] bg-white p-6 shadow-sm">
              <h3 className="font-serif text-xl font-bold text-[#0B2447]">{x.t}</h3>
              <span className="mt-2 block h-0.5 w-10 bg-[#D4A017]" />
              <p className="mt-3 text-sm text-[#475569]">{x.b}</p>
            </div>
          ))}
        </div>
      </Reveal>
    </section>
  );
}

function WhyChooseUs() {
  return (
    <section className="bg-[#F4F6FA] py-20">
      <div className="mx-auto max-w-[1200px] px-4">
        <Reveal>
          <h2 className="text-center font-serif text-3xl font-bold text-[#0B2447] sm:text-4xl">Why Choose Us</h2>
          <span className="mx-auto mt-3 block h-1 w-16 rounded bg-[#D4A017]" />
        </Reveal>
        <div className="mt-10 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {C.whyChooseUs.map((w) => (
            <Reveal key={w.title}>
              <div className="rounded-xl border border-[#cbd5e1] bg-white p-6 shadow-sm transition hover:-translate-y-1 hover:shadow-md">
                <h3 className="font-serif text-lg font-bold text-[#0B2447]">{w.title}</h3>
                <p className="mt-2 text-sm text-[#475569]">{w.body}</p>
              </div>
            </Reveal>
          ))}
        </div>
      </div>
    </section>
  );
}

function Programmes() {
  const [filter, setFilter] = useState<"all" | "ug" | "pg" | "diploma">("all");
  const [modal, setModal] = useState<any>(null);
  const list = C.programmes.filter((p) => filter === "all" || p.level === filter);
  return (
    <section id="programmes" className="scroll-mt-24 mx-auto max-w-[1200px] px-4 py-20">
      <Reveal>
        <h2 className="font-serif text-3xl font-bold text-[#0B2447] sm:text-4xl">Programmes Offered</h2>
        <span className="mt-3 block h-1 w-16 rounded bg-[#D4A017]" />
        <div className="mt-6 flex flex-wrap gap-2">
          {(["all", "ug", "pg", "diploma"] as const).map((f) => (
            <button key={f} onClick={() => setFilter(f)} className={`rounded-full px-4 py-1.5 text-sm font-semibold ${filter === f ? "bg-[#0B2447] text-white" : "border border-[#cbd5e1] bg-white text-[#0B2447] hover:bg-[#F4F6FA]"}`}>
              {f === "all" ? "All" : f === "ug" ? "Undergraduate" : f === "pg" ? "Postgraduate" : "Diploma"}
            </button>
          ))}
        </div>
      </Reveal>
      <div className="mt-8 overflow-hidden">
        <div className="flex gap-5 overflow-x-auto pb-4 scroll-smooth snap-x">
          {list.map((p) => (
            <div key={p.name} className="min-w-[260px] snap-start overflow-hidden rounded-xl border border-[#cbd5e1] bg-white shadow-sm transition hover:-translate-y-1 hover:shadow-md">
              <div className="relative h-40 w-full overflow-hidden">
                <Image src={p.image} alt={p.name} fill sizes="260px" className="object-cover transition-transform duration-500 hover:scale-105" />
              </div>
              <div className="p-4">
                <h3 className="font-serif text-lg font-bold text-[#0B2447]">{p.name}</h3>
                <p className="mt-1 text-xs text-[#475569]">{p.desc}</p>
                <div className="mt-2 flex gap-3 text-xs text-[#475569]">
                  <span>{p.duration}</span><span>•</span><span>{p.seats} seats</span>
                </div>
                <button onClick={() => setModal(p)} className="mt-3 text-sm font-semibold text-[#0B2447] hover:underline">Learn more →</button>
              </div>
            </div>
          ))}
        </div>
      </div>
      {modal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4" onClick={() => setModal(null)}>
          <div className="max-w-md rounded-2xl bg-white p-6 shadow-xl" onClick={(e) => e.stopPropagation()}>
            <div className="flex items-center justify-between">
              <h3 className="font-serif text-xl font-bold text-[#0B2447]">{modal.name}</h3>
              <button onClick={() => setModal(null)} className="text-xl">✕</button>
            </div>
            <p className="mt-3 text-sm text-[#475569]">{modal.details}</p>
            <p className="mt-2 text-xs text-[#475569]">Duration: {modal.duration} · Seats: {modal.seats}</p>
          </div>
        </div>
      )}
    </section>
  );
}

function Stats() {
  return (
    <section className="bg-gradient-to-r from-[#0B2447] to-[#19376D] py-14 text-white">
      <div className="mx-auto grid max-w-[1200px] grid-cols-2 gap-6 px-4 md:grid-cols-4">
        {C.facts.map((f) => (
          <div key={f.label} className="text-center transition hover:-translate-y-1">
            <div className="text-3xl font-bold text-[#D4A017] sm:text-4xl"><CountUp value={f.value} suffix={f.suffix} /></div>
            <div className="mt-1 text-sm opacity-90">{f.label}</div>
          </div>
        ))}
      </div>
    </section>
  );
}

function AdmissionProcess() {
  return (
    <section id="admission" className="scroll-mt-24 mx-auto max-w-[1200px] px-4 py-20">
      <Reveal>
        <h2 className="font-serif text-3xl font-bold text-[#0B2447] sm:text-4xl">Admission Process</h2>
        <span className="mt-3 block h-1 w-16 rounded bg-[#D4A017]" />
      </Reveal>
      <div className="mt-10 grid gap-6 md:grid-cols-4">
        {C.admissionSteps.map((s, i) => (
          <div key={s.title} className="relative rounded-xl border border-[#cbd5e1] bg-white p-6 shadow-sm">
            <div className="flex h-10 w-10 items-center justify-center rounded-full bg-[#D4A017] font-bold text-[#0B2447]">{i + 1}</div>
            <h3 className="mt-4 font-serif text-lg font-bold text-[#0B2447]">{s.title}</h3>
            <p className="mt-2 text-sm text-[#475569]">{s.body}</p>
          </div>
        ))}
      </div>
      <div className="mt-10 grid gap-6 md:grid-cols-2">
        <div className="rounded-xl border border-[#cbd5e1] bg-white p-6 shadow-sm">
          <h3 className="font-serif text-lg font-bold text-[#0B2447]">Documents Required</h3>
          <ul className="mt-3 list-disc space-y-1 pl-5 text-sm text-[#475569]">
            {C.admissionDocs.map((d) => <li key={d}>{d}</li>)}
          </ul>
        </div>
        <div className="rounded-xl border border-[#cbd5e1] bg-white p-6 shadow-sm">
          <h3 className="font-serif text-lg font-bold text-[#0B2447]">Important Dates</h3>
          <ul className="mt-3 space-y-2 text-sm text-[#475569]">
            {C.admissionDates.map((d) => (
              <li key={d.label} className="flex justify-between"><span>{d.label}</span><span className="font-semibold text-[#0B2447]">{d.value}</span></li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  );
}

function Fees() {
  return (
    <section id="fees" className="scroll-mt-24 bg-[#F4F6FA] py-20">
      <div className="mx-auto max-w-[1200px] px-4">
        <Reveal>
          <h2 className="font-serif text-3xl font-bold text-[#0B2447] sm:text-4xl">Fee Structure (Demo)</h2>
          <span className="mt-3 block h-1 w-16 rounded bg-[#D4A017]" />
        </Reveal>
        <div className="mt-8 overflow-hidden rounded-xl border border-[#cbd5e1] bg-white shadow-sm">
          <table className="w-full text-sm">
            <thead className="bg-[#0B2447] text-white">
              <tr><th className="px-4 py-3 text-left">Programme</th><th className="px-4 py-3 text-right">Amount (per year)</th></tr>
            </thead>
            <tbody>
              {C.feeTable.map((f, i) => (
                <tr key={f.programme} className={i % 2 === 0 ? "bg-white" : "bg-[#F4F6FA]"}>
                  <td className="px-4 py-3 text-[#1a2332]">{f.programme}</td>
                  <td className="px-4 py-3 text-right font-semibold text-[#0B2447]">{f.amount}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <button className="mt-6 rounded-md bg-[#D4A017] px-6 py-2.5 font-semibold text-[#0B2447] hover:opacity-90" onClick={() => alert("Demo: prospectus download coming soon.")}>Download Prospectus</button>
      </div>
    </section>
  );
}

function Faculty() {
  return (
    <section className="mx-auto max-w-[1200px] px-4 py-20">
      <Reveal>
        <h2 className="font-serif text-3xl font-bold text-[#0B2447] sm:text-4xl">Departments & Faculty</h2>
        <span className="mt-3 block h-1 w-16 rounded bg-[#D4A017]" />
      </Reveal>
      <div className="mt-8 flex gap-4 overflow-x-auto pb-4">
        {C.faculty.map((f) => (
          <div key={f.name} className="min-w-[220px] rounded-xl border border-[#cbd5e1] bg-white p-4 text-center shadow-sm">
            <img src={f.photo} alt={f.name} className="mx-auto h-20 w-20 rounded-full object-cover ring-2 ring-[#D4A017]" />
            <div className="mt-3 font-semibold text-[#0B2447]">{f.name}</div>
            <div className="text-xs text-[#475569]">{f.designation}</div>
            <div className="text-xs text-[#475569]">{f.qualification}</div>
            <div className="mt-1 text-xs font-medium text-[#D4A017]">{f.department}</div>
          </div>
        ))}
      </div>
    </section>
  );
}

function Placements() {
  return (
    <section id="placements" className="scroll-mt-24 bg-[#F4F6FA] py-20">
      <div className="mx-auto max-w-[1200px] px-4">
        <Reveal>
          <h2 className="font-serif text-3xl font-bold text-[#0B2447] sm:text-4xl">Placements</h2>
          <span className="mt-3 block h-1 w-16 rounded bg-[#D4A017]" />
        </Reveal>
        <div className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {C.placementStats.map((s) => (
            <div key={s.label} className="rounded-xl border border-[#cbd5e1] bg-white p-6 text-center shadow-sm">
              <div className="text-2xl font-bold text-[#0B2447]">{s.value}</div>
              <div className="mt-1 text-sm text-[#475569]">{s.label}</div>
            </div>
          ))}
        </div>
        <div className="mt-10 overflow-hidden">
          <div className="flex animate-marquee gap-6 whitespace-nowrap">
            {[...C.recruiters, ...C.recruiters].map((r, i) => (
              <span key={i} className="inline-block rounded-lg border border-[#cbd5e1] bg-white px-6 py-3 text-sm font-semibold text-[#0B2447] shadow-sm">{r}</span>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}

function Testimonials() {
  const [i, setI] = useState(0);
  return (
    <section className="mx-auto max-w-[1200px] px-4 py-20">
      <Reveal>
        <h2 className="font-serif text-3xl font-bold text-[#0B2447] sm:text-4xl">Student Testimonials</h2>
        <span className="mt-3 block h-1 w-16 rounded bg-[#D4A017]" />
      </Reveal>
      <div className="mt-8 rounded-2xl border border-[#cbd5e1] bg-white p-8 shadow-sm">
        <div className="text-lg italic text-[#475569]">"{C.testimonials[i].text}"</div>
        <div className="mt-4 flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-full bg-[#0B2447] text-sm font-bold text-white">{C.testimonials[i].name[0]}</div>
          <div>
            <div className="font-semibold text-[#0B2447]">{C.testimonials[i].name}</div>
            <div className="text-xs text-[#475569]">{C.testimonials[i].course}</div>
          </div>
          <div className="ml-auto text-[#D4A017]">{"★".repeat(C.testimonials[i].stars)}</div>
        </div>
        <div className="mt-6 flex gap-2">
          {C.testimonials.map((_, idx) => (
            <button key={idx} onClick={() => setI(idx)} className={`h-2 w-2 rounded-full ${idx === i ? "bg-[#0B2447]" : "bg-[#cbd5e1]"}`} aria-label={`Review ${idx + 1}`} />
          ))}
        </div>
      </div>
    </section>
  );
}

function NoticesEvents() {
  const [paused, setPaused] = useState(false);
  const doubled = [...C.notices, ...C.notices];
  return (
    <section id="notices" className="scroll-mt-24 bg-[#F4F6FA] py-20">
      <div className="mx-auto max-w-[1200px] px-4">
        <div className="grid gap-8 md:grid-cols-2">
          <div>
            <h2 className="font-serif text-2xl font-bold text-[#0B2447] sm:text-3xl">Latest Notices</h2>
            <span className="mt-2 block h-1 w-12 rounded bg-[#D4A017]" />
            <div className="relative mt-5 h-[400px] overflow-hidden rounded-xl border border-[#cbd5e1] bg-white shadow-sm" style={{ maskImage: "linear-gradient(to bottom, transparent, black 10%, black 90%, transparent)" }} onMouseEnter={() => setPaused(true)} onMouseLeave={() => setPaused(false)}>
              <div className={`flex flex-col gap-2 p-3 ${paused ? "" : "animate-scroll-up"}`}>
                {doubled.map((n, i) => (
                  <div key={i} className="flex items-start gap-3 rounded-lg border border-[#cbd5e1] bg-[#F4F6FA] p-3">
                    <span className="shrink-0 text-xs font-semibold text-[#a16207]">{n.date}</span>
                    <div className="flex-1">
                      <div className="text-sm font-medium text-[#1a2332]">{n.title}</div>
                      <span className="mt-1 inline-block rounded bg-[#0B2447]/10 px-2 py-0.5 text-xs text-[#0B2447]">{n.category}</span>
                      {n.isNew && <span className="ml-2 inline-block rounded bg-[#D4A017] px-2 py-0.5 text-xs font-bold text-[#0B2447]">NEW</span>}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
          <div>
            <h2 className="font-serif text-2xl font-bold text-[#0B2447] sm:text-3xl">Upcoming Events</h2>
            <span className="mt-2 block h-1 w-12 rounded bg-[#D4A017]" />
            <div className="relative mt-5 h-[400px] overflow-hidden rounded-xl border border-[#cbd5e1] bg-white shadow-sm" style={{ maskImage: "linear-gradient(to bottom, transparent, black 10%, black 90%, transparent)" }} onMouseEnter={() => setPaused(true)} onMouseLeave={() => setPaused(false)}>
              <div className={`flex flex-col gap-3 p-3 ${paused ? "" : "animate-scroll-up"}`}>
                {[...C.events, ...C.events].map((e, i) => (
                  <div key={i} className="flex items-start gap-3 rounded-lg border border-[#cbd5e1] bg-white p-3">
                    <div className="flex h-12 w-12 shrink-0 flex-col items-center justify-center rounded-md bg-[#D4A017] text-[#0B2447]">
                      <span className="text-xs font-bold">{e.day}</span>
                      <span className="text-[10px] uppercase">{e.month}</span>
                    </div>
                    <div>
                      <div className="font-semibold text-[#0B2447]">{e.title}</div>
                      <div className="text-xs text-[#475569]">{e.venue} · {e.time}</div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}

function Gallery() {
  const [lightbox, setLightbox] = useState<string | null>(null);
  return (
    <section className="mx-auto max-w-[1200px] px-4 py-20">
      <Reveal>
        <h2 className="font-serif text-3xl font-bold text-[#0B2447] sm:text-4xl">Campus Life</h2>
        <span className="mt-3 block h-1 w-16 rounded bg-[#D4A017]" />
      </Reveal>
      <div className="mt-8 space-y-4 overflow-hidden">
        <div className="flex gap-4 animate-marquee">
          {C.gallery.map((g) => (
            <figure key={g.caption} onClick={() => setLightbox(g.src)} className="relative h-48 w-72 shrink-0 cursor-pointer overflow-hidden rounded-xl">
              <Image src={g.src} alt={g.alt} width={288} height={192} className="h-full w-full object-cover transition-transform duration-500 hover:scale-105" />
              <figcaption className="absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/70 to-transparent px-3 pb-2 pt-8 text-sm font-semibold text-white">{g.caption}</figcaption>
            </figure>
          ))}
        </div>
        <div className="flex gap-4 animate-marquee-reverse">
          {[...C.gallery].reverse().map((g) => (
            <figure key={g.caption + "r"} onClick={() => setLightbox(g.src)} className="relative h-48 w-72 shrink-0 cursor-pointer overflow-hidden rounded-xl">
              <Image src={g.src} alt={g.alt} width={288} height={192} className="h-full w-full object-cover transition-transform duration-500 hover:scale-105" />
              <figcaption className="absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/70 to-transparent px-3 pb-2 pt-8 text-sm font-semibold text-white">{g.caption}</figcaption>
            </figure>
          ))}
        </div>
      </div>
      {lightbox && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 p-4" onClick={() => setLightbox(null)}>
          <button className="absolute right-4 top-4 text-3xl text-white" onClick={() => setLightbox(null)}>✕</button>
          <Image src={lightbox} alt="Campus photo" width={1200} height={800} className="max-h-[90vh] w-auto rounded-lg" />
        </div>
      )}
    </section>
  );
}

function Facilities() {
  const map: Record<string, any> = { Library, Monitor, Wifi, Trophy, Utensils, Home, Bus, Heart };
  return (
    <section className="bg-[#F4F6FA] py-20">
      <div className="mx-auto max-w-[1200px] px-4">
        <Reveal>
          <h2 className="font-serif text-3xl font-bold text-[#0B2447] sm:text-4xl">Facilities</h2>
          <span className="mt-3 block h-1 w-16 rounded bg-[#D4A017]" />
        </Reveal>
        <div className="mt-8 grid grid-cols-2 gap-4 sm:grid-cols-4">
          {C.facilities.map((f) => {
            const Ic = map[f.icon] ?? BookOpen;
            return (
              <div key={f.label} className="flex flex-col items-center gap-2 rounded-xl border border-[#cbd5e1] bg-white p-5 text-center shadow-sm transition hover:-translate-y-1">
                <Ic className="h-7 w-7 text-[#0B2447]" />
                <span className="text-sm font-semibold text-[#0B2447]">{f.label}</span>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}

function Clubs() {
  return (
    <section className="mx-auto max-w-[1200px] px-4 py-20">
      <Reveal>
        <h2 className="font-serif text-3xl font-bold text-[#0B2447] sm:text-4xl">Clubs & Societies</h2>
        <span className="mt-3 block h-1 w-16 rounded bg-[#D4A017]" />
      </Reveal>
      <div className="mt-8 flex flex-wrap gap-3">
        {C.clubs.map((c) => (
          <span key={c} className="rounded-full border border-[#cbd5e1] bg-white px-4 py-2 text-sm font-medium text-[#0B2447] shadow-sm">{c}</span>
        ))}
      </div>
    </section>
  );
}

function WhyChoose() { return null; }

function FAQ() {
  const [open, setOpen] = useState<number | null>(null);
  return (
    <section className="bg-[#F4F6FA] py-20">
      <div className="mx-auto max-w-[1200px] px-4">
        <Reveal>
          <h2 className="font-serif text-3xl font-bold text-[#0B2447] sm:text-4xl">Frequently Asked Questions</h2>
          <span className="mt-3 block h-1 w-16 rounded bg-[#D4A017]" />
        </Reveal>
        <div className="mt-8 space-y-3">
          {C.faqs.map((f, i) => (
            <div key={f.q} className="rounded-xl border border-[#cbd5e1] bg-white shadow-sm">
              <button onClick={() => setOpen(open === i ? null : i)} className="flex w-full items-center justify-between px-5 py-4 text-left font-semibold text-[#0B2447]">
                {f.q}
                <ChevronDown className={`h-5 w-5 transition-transform ${open === i ? "rotate-180" : ""}`} />
              </button>
              {open === i && <div className="px-5 pb-4 text-sm text-[#475569]">{f.a}</div>}
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

function Contact() {
  const [form, setForm] = useState({ name: "", email: "", phone: "", message: "" });
  const [msg, setMsg] = useState("");
  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!form.name || !form.email || !form.message) { setMsg("Please fill all required fields."); return; }
    setMsg("Thank you! We will get back to you soon.");
    setForm({ name: "", email: "", phone: "", message: "" });
  };
  return (
    <section id="contact" className="scroll-mt-24 mx-auto max-w-[1200px] px-4 py-20">
      <Reveal>
        <h2 className="font-serif text-3xl font-bold text-[#0B2447] sm:text-4xl">Contact Us</h2>
        <span className="mt-3 block h-1 w-16 rounded bg-[#D4A017]" />
      </Reveal>
      <div className="mt-8 grid gap-8 md:grid-cols-2">
        <div className="space-y-4 text-[#475569]">
          <div><strong className="text-[#0B2447]">Address:</strong> {C.address}</div>
          <div><strong className="text-[#0B2447]">Phone:</strong> {C.phone}</div>
          <div><strong className="text-[#0B2447]">Email:</strong> {C.email}</div>
          <div><strong className="text-[#0B2447]">Office Hours:</strong> {C.officeHours}</div>
          <div className="mt-4 h-48 rounded-xl bg-[#F4F6FA] border border-[#cbd5e1] flex items-center justify-center text-[#475569]">Map placeholder</div>
        </div>
        <form onSubmit={submit} className="space-y-4 rounded-xl border border-[#cbd5e1] bg-white p-6 shadow-sm">
          <input value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} placeholder="Name *" className="w-full rounded-md border border-[#cbd5e1] px-3 py-2" />
          <input value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} placeholder="Email *" type="email" className="w-full rounded-md border border-[#cbd5e1] px-3 py-2" />
          <input value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} placeholder="Phone" className="w-full rounded-md border border-[#cbd5e1] px-3 py-2" />
          <textarea value={form.message} onChange={(e) => setForm({ ...form, message: e.target.value })} placeholder="Message *" rows={4} className="w-full rounded-md border border-[#cbd5e1] px-3 py-2" />
          <button type="submit" className="rounded-md bg-[#0B2447] px-6 py-2.5 font-semibold text-white hover:opacity-90">Send Message</button>
          {msg && <p className="text-sm text-[#0B2447]">{msg}</p>}
        </form>
      </div>
    </section>
  );
}

function Affiliations() {
  return (
    <section className="bg-[#F4F6FA] py-12">
      <div className="mx-auto max-w-[1200px] px-4">
        <h3 className="text-center font-serif text-xl font-bold text-[#0B2447]">Affiliations & Partners</h3>
        <div className="mt-6 overflow-hidden">
          <div className="flex animate-marquee gap-6 whitespace-nowrap">
            {[...C.affiliations, ...C.affiliations].map((a, i) => (
              <span key={i} className="inline-block rounded-lg border border-[#cbd5e1] bg-white px-5 py-2 text-sm text-[#475569]">{a}</span>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}

function Newsletter() {
  const [email, setEmail] = useState("");
  const [msg, setMsg] = useState("");
  return (
    <section className="bg-[#0B2447] py-14 text-white">
      <div className="mx-auto max-w-[1200px] px-4 text-center">
        <h2 className="font-serif text-2xl font-bold sm:text-3xl">Stay Updated</h2>
        <p className="mt-2 opacity-90">Subscribe to college updates.</p>
        <form onSubmit={(e) => { e.preventDefault(); setMsg(email ? "Subscribed! (demo)" : "Enter email"); }} className="mx-auto mt-5 flex max-w-md gap-2">
          <input value={email} onChange={(e) => setEmail(e.target.value)} placeholder="Your email" className="flex-1 rounded-md px-3 py-2 text-[#1a2332]" />
          <button type="submit" className="rounded-md bg-[#D4A017] px-5 py-2 font-semibold text-[#0B2447]">Subscribe</button>
        </form>
        {msg && <p className="mt-3 text-sm">{msg}</p>}
      </div>
    </section>
  );
}

function AdmissionProcess2() { return null; }

export function CollegeLanding() {
  const [progress, setProgress] = useState(0);
  const [showTop, setShowTop] = useState(false);
  useEffect(() => {
    const onScroll = () => {
      const h = document.documentElement;
      const p = (h.scrollTop / (h.scrollHeight - h.clientHeight)) * 100;
      setProgress(isFinite(p) ? p : 0);
      setShowTop(h.scrollTop > 400);
    };
    window.addEventListener("scroll", onScroll);
    return () => window.removeEventListener("scroll", onScroll);
  }, []);
  return (
    <div className="college-site font-[family-name:var(--font-college)] text-[#1a2332]">
      <div className="fixed left-0 top-0 z-[60] h-1 bg-[#D4A017] transition-all" style={{ width: `${progress}%` }} />
      <TopBar />
      <Header />
      <HeroSlider />
      <InfoCards />
      <About />
      <WhyChooseUs />
      <Programmes />
      <Stats />
      <AdmissionProcess />
      <Fees />
      <Faculty />
      <Placements />
      <Testimonials />
      <NoticesEvents />
      <Gallery />
      <Facilities />
      <Clubs />
      <FAQ />
      <Contact />
      <Affiliations />
      <Newsletter />
      {showTop && (
        <button onClick={() => window.scrollTo({ top: 0, behavior: "smooth" })} className="fixed bottom-4 left-4 z-40 flex h-10 w-10 items-center justify-center rounded-full bg-[#0B2447] text-white shadow-lg hover:opacity-90" aria-label="Back to top">↑</button>
      )}
    </div>
  );
}
