"use client";
import { Playfair_Display, Source_Sans_3 } from "next/font/google";
import Image from "next/image";
import Link from "next/link";
import { ArrowRight, BookOpen, CalendarDays, FileText, GraduationCap, Library, Newspaper, Trophy } from "lucide-react";
import { brand, type BrandLink } from "@/lib/brand";
import { useLanguage } from "@/context/LanguageContext";
import { useWidget } from "@/components/chat/ChatWidget";
import { BannerCarousel } from "./BannerCarousel";

const serif = Playfair_Display({ subsets: ["latin"], variable: "--font-serif", display: "swap", weight: ["400", "600", "700", "800"] });
const sans = Source_Sans_3({ subsets: ["latin"], variable: "--font-college", display: "swap", weight: ["300", "400", "600", "700"] });

const isExternal = (href: string) => /^https?:\/\//i.test(href);
function A({ link, className }: { link: BrandLink; className?: string }) {
  return isExternal(link.href) ? (
    <a href={link.href} target="_blank" rel="noopener noreferrer" className={className}>{link.label}</a>
  ) : (
    <Link href={link.href} className={className}>{link.label}</Link>
  );
}

const PEXELS = {
  campus: "https://images.pexels.com/photos/256490/pexels-photo-256490.jpeg?auto=compress&cs=tinysrgb&w=1600",
  classroom: "https://images.pexels.com/photos/256541/pexels-photo-256541.jpeg?auto=compress&cs=tinysrgb&w=1600",
  library: "https://images.pexels.com/photos/159711/books-bookstore-book-reading-159711.jpeg?auto=compress&cs=tinysrgb&w=1600",
  lab: "https://images.pexels.com/photos/2280549/pexels-photo-2280549.jpeg?auto=compress&cs=tinysrgb&w=1600",
  graduation: "https://images.pexels.com/photos/267885/pexels-photo-267885.jpeg?auto=compress&cs=tinysrgb&w=1600",
  sports: "https://images.pexels.com/photos/209977/pexels-photo-209977.jpeg?auto=compress&cs=tinysrgb&w=1600",
  students: "https://images.pexels.com/photos/1438081/pexels-photo-1438081.jpeg?auto=compress&cs=tinysrgb&w=1600",
};

const quickLinks = [
  { title: "Admissions", body: "Apply for 2026-27", href: brand.applyLink?.href ?? "/notices", icon: GraduationCap },
  { title: "Fee Structure", body: "UG & PG fees", href: "/notices", icon: FileText },
  { title: "Exam Timetable", body: "Semester schedule", href: "/notices", icon: CalendarDays },
  { title: "Academic Calendar", body: "Term dates", href: "/notices", icon: BookOpen },
  { title: "Circulars", body: "Latest notices", href: "/notices", icon: Newspaper },
  { title: "Results", body: "Degree results", href: "/notices", icon: Trophy },
];

export function CollegeLanding() {
  const { t } = useLanguage();
  const widget = useWidget();
  return (
    <div className={`${serif.variable} ${sans.variable} college-site font-[family-name:var(--font-college)] text-[#1a2332]`}>
      {/* Notice ticker */}
      <div className="bg-[#1e3a5f] text-white">
        <div className="mx-auto flex max-w-7xl items-center gap-3 px-4 py-2 text-sm">
          <span className="shrink-0 rounded bg-[#a16207] px-2 py-0.5 text-xs font-bold uppercase tracking-wide">Latest</span>
          <p className="truncate opacity-95">
            Admissions open for 2026-27 · Exam timetable published · Convocation ceremony on 12 Dec 2026 · Library new arrivals
          </p>
        </div>
      </div>

      {/* Hero banner */}
      <section className="relative">
        <div className="relative h-[420px] w-full overflow-hidden sm:h-[520px]">
          <Image src={PEXELS.campus} alt="College campus building" fill priority sizes="100vw" className="object-cover" />
          <div className="absolute inset-0 bg-gradient-to-r from-[#1e3a5f]/85 via-[#1e3a5f]/55 to-transparent" />
          <div className="relative mx-auto flex h-full max-w-7xl items-center px-4">
            <div className="max-w-2xl text-white">
              {brand.tagline && <p className="mb-3 text-sm font-semibold uppercase tracking-widest text-[#f6c344]">{brand.tagline}</p>}
              <h1 className="font-serif text-4xl font-bold leading-tight sm:text-5xl md:text-6xl">{brand.heroTitle ?? brand.name}</h1>
              <p className="mt-4 text-lg opacity-95 sm:text-xl">{brand.heroBody ?? "A premier institution of higher learning."}</p>
              <div className="mt-8 flex flex-wrap gap-3">
                <button onClick={() => widget.open()} className="inline-flex h-12 items-center gap-2 rounded-md bg-[#a16207] px-6 font-semibold text-white hover:opacity-90">
                  Ask Helpdesk
                </button>
                {brand.applyLink && (
                  <A link={brand.applyLink} className="inline-flex h-12 items-center gap-2 rounded-md border-2 border-white px-6 font-semibold text-white hover:bg-white/10" />
                )}
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Quick links */}
      <section className="border-y border-[#cbd5e1] bg-white">
        <div className="mx-auto grid max-w-7xl grid-cols-2 gap-px bg-[#cbd5e1] sm:grid-cols-3 lg:grid-cols-6">
          {quickLinks.map(({ title, body, href, icon: Icon }) => (
            <Link key={title} href={href} className="flex flex-col items-center gap-2 bg-white px-3 py-6 text-center hover:bg-[#f8fafc]">
              <Icon className="h-7 w-7 text-[#1e3a5f]" aria-hidden />
              <span className="font-semibold text-[#1e3a5f]">{title}</span>
              <span className="text-xs text-[#475569]">{body}</span>
            </Link>
          ))}
        </div>
      </section>

      {/* About */}
      <section className="mx-auto max-w-7xl px-4 py-16">
        <div className="grid gap-10 md:grid-cols-2">
          <div>
            <h2 className="font-serif text-3xl font-bold text-[#1e3a5f] sm:text-4xl">About the College</h2>
            <span className="mt-3 block h-1 w-16 rounded bg-[#a16207]" aria-hidden />
            <div className="mt-5 space-y-4 text-[#475569]">
              {(brand.overview.length ? brand.overview : ["A premier multi-faculty institution of higher learning, committed to academic excellence and holistic development."]).map((p) => (
                <p key={p}>{p}</p>
              ))}
            </div>
            {brand.site && (
              <a href={`${brand.site}/about-us/`} target="_blank" rel="noopener noreferrer" className="mt-5 inline-flex items-center gap-1.5 font-semibold text-[#1e3a5f] hover:underline">
                Read more <ArrowRight className="h-4 w-4" aria-hidden />
              </a>
            )}
          </div>
          <div className="relative h-72 overflow-hidden rounded-lg shadow-md sm:h-96">
            <Image src={brand.overviewImage?.src ?? PEXELS.campus} alt={brand.overviewImage?.alt ?? "College campus"} fill sizes="(max-width:768px) 100vw, 50vw" className="object-cover" />
          </div>
        </div>
      </section>

      {/* Programmes */}
      <section className="bg-[#f8fafc] py-16">
        <div className="mx-auto max-w-7xl px-4">
          <h2 className="font-serif text-3xl font-bold text-[#1e3a5f] sm:text-4xl">Programmes Offered</h2>
          <span className="mt-3 block h-1 w-16 rounded bg-[#a16207]" aria-hidden />
          <div className="mt-8 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
            {[
              { name: "B.Sc.", desc: "Science & Technology", img: PEXELS.lab },
              { name: "B.Com.", desc: "Commerce & Finance", img: PEXELS.classroom },
              { name: "B.A.", desc: "Arts & Humanities", img: PEXELS.students },
              { name: "B.Tech", desc: "Engineering", img: PEXELS.campus },
            ].map((p) => (
              <div key={p.name} className="overflow-hidden rounded-lg border border-[#cbd5e1] bg-white shadow-sm">
                <div className="relative h-40 w-full">
                  <Image src={p.img} alt={p.name + " programme"} fill sizes="(max-width:640px) 100vw, 25vw" className="object-cover" />
                </div>
                <div className="p-4">
                  <h3 className="font-serif text-xl font-bold text-[#1e3a5f]">{p.name}</h3>
                  <p className="mt-1 text-sm text-[#475569]">{p.desc}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Stats */}
      {brand.facts.length > 0 && (
        <section className="bg-[#1e3a5f] py-12 text-white">
          <div className="mx-auto grid max-w-7xl grid-cols-2 gap-6 px-4 md:grid-cols-4">
            {brand.facts.map((f) => (
              <div key={f.label} className="text-center">
                <div className="text-3xl font-bold text-[#f6c344] sm:text-4xl">{f.value}</div>
                <div className="mt-1 text-sm opacity-90">{f.label}</div>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Notices & Events */}
      <section className="mx-auto max-w-7xl px-4 py-16">
        <div className="grid gap-10 md:grid-cols-2">
          <div>
            <h2 className="font-serif text-2xl font-bold text-[#1e3a5f] sm:text-3xl">Latest Notices</h2>
            <span className="mt-2 block h-1 w-12 rounded bg-[#a16207]" aria-hidden />
            <ul className="mt-5 divide-y divide-[#cbd5e1]">
              {[
                { date: "12 Nov 2026", title: "Admission notice for 2026-27 academic year" },
                { date: "08 Nov 2026", title: "Exam timetable published for semester exams" },
                { date: "02 Nov 2026", title: "Fee payment deadline extended" },
                { date: "28 Oct 2026", title: "Convocation ceremony schedule" },
              ].map((n) => (
                <li key={n.title} className="flex gap-4 py-3">
                  <span className="shrink-0 text-sm font-semibold text-[#a16207]">{n.date}</span>
                  <span className="text-[#1a2332]">{n.title}</span>
                </li>
              ))}
            </ul>
          </div>
          <div>
            <h2 className="font-serif text-2xl font-bold text-[#1e3a5f] sm:text-3xl">Upcoming Events</h2>
            <span className="mt-2 block h-1 w-12 rounded bg-[#a16207]" aria-hidden />
            <ul className="mt-5 space-y-4">
              {[
                { date: "15 Dec 2026", title: "Annual Sports Meet" },
                { date: "20 Dec 2026", title: "Cultural Fest" },
                { date: "05 Jan 2027", title: "Science Exhibition" },
              ].map((e) => (
                <li key={e.title} className="flex items-start gap-3 rounded border border-[#cbd5e1] bg-white p-4">
                  <CalendarDays className="mt-0.5 h-5 w-5 shrink-0 text-[#1e3a5f]" aria-hidden />
                  <div>
                    <div className="font-semibold">{e.title}</div>
                    <div className="text-sm text-[#475569]">{e.date}</div>
                  </div>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </section>

      {/* Campus life gallery */}
      <section className="bg-[#f8fafc] py-16">
        <div className="mx-auto max-w-7xl px-4">
          <h2 className="font-serif text-3xl font-bold text-[#1e3a5f] sm:text-4xl">Campus Life</h2>
          <span className="mt-3 block h-1 w-16 rounded bg-[#a16207]" aria-hidden />
          <div className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {[
              { src: PEXELS.library, alt: "College library", caption: "Central Library" },
              { src: PEXELS.lab, alt: "Computer lab", caption: "Computer Lab" },
              { src: PEXELS.sports, alt: "Sports ground", caption: "Sports Ground" },
              { src: PEXELS.classroom, alt: "Classroom", caption: "Classrooms" },
              { src: PEXELS.graduation, alt: "Graduation ceremony", caption: "Convocation" },
              { src: PEXELS.students, alt: "Students on campus", caption: "Campus Life" },
            ].map((g) => (
              <figure key={g.caption} className="group relative overflow-hidden rounded-lg">
                <div className="relative h-56 w-full">
                  <Image src={g.src} alt={g.alt} fill sizes="(max-width:640px) 100vw, 33vw" className="object-cover transition duration-500 group-hover:scale-105" />
                </div>
                <figcaption className="absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/70 to-transparent px-3 pb-2 pt-8 text-sm font-semibold text-white">
                  {g.caption}
                </figcaption>
              </figure>
            ))}
          </div>
        </div>
      </section>

      {/* Helpdesk section */}
      <section className="mx-auto max-w-7xl px-4 py-16">
        <div className="rounded-lg border border-[#cbd5e1] bg-white p-8 shadow-sm">
          <h2 className="font-serif text-2xl font-bold text-[#1e3a5f] sm:text-3xl">Need quick help?</h2>
          <p className="mt-3 text-[#475569]">
            The Smart Student Helpdesk answers questions about admissions, fees, exams, timetables and notices — in English, Hindi, Marathi and Hinglish — using only official college documents, with the source shown for every answer. Click the floating "Ask" button at the bottom-right to start.
          </p>
          <button onClick={() => widget.open()} className="mt-5 inline-flex h-11 items-center gap-2 rounded-md bg-[#1e3a5f] px-5 font-semibold text-white hover:opacity-90">
            Open Helpdesk
          </button>
        </div>
      </section>
    </div>
  );
}
