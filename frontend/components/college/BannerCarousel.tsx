"use client";
import { useCallback, useEffect, useState } from "react";
import { ChevronLeft, ChevronRight } from "lucide-react";
import type { BrandSlide } from "@/lib/brand";
import { cn } from "@/lib/utils";

const INTERVAL_MS = 6000;

/** Full-width banner slider, like the college website's home page. Pauses on hover/focus, honours reduced motion. */
export function BannerCarousel({ slides }: { slides: BrandSlide[] }) {
  const count = slides.length;
  const [index, setIndex] = useState(0);
  const [paused, setPaused] = useState(false);
  const [reduced, setReduced] = useState(false);

  useEffect(() => {
    setReduced(window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  }, []);

  useEffect(() => {
    if (paused || reduced || count < 2) return;
    const id = window.setInterval(() => setIndex((i) => (i + 1) % count), INTERVAL_MS);
    return () => window.clearInterval(id);
  }, [paused, reduced, count, index]); // index: restart the timer after a manual change

  const go = useCallback((n: number) => setIndex((n + count) % count), [count]);
  if (count === 0) return null;

  const arrow = "absolute top-1/2 z-10 flex h-10 w-10 -translate-y-1/2 items-center justify-center rounded-full bg-surface/85 text-ink shadow hover:bg-surface sm:h-12 sm:w-12";

  return (
    <section
      aria-roledescription="carousel"
      aria-label="College highlights"
      className="relative"
      onMouseEnter={() => setPaused(true)}
      onMouseLeave={() => setPaused(false)}
      onFocus={() => setPaused(true)}
      onBlur={() => setPaused(false)}
    >
      <div className="relative aspect-[1600/622] w-full overflow-hidden bg-brand">
        {slides.map((s, i) => {
          const img = (
            // eslint-disable-next-line @next/next/no-img-element
            <img
              src={s.src}
              alt={s.alt}
              width={1600}
              height={622}
              className="h-full w-full object-cover"
              loading={i === 0 ? "eager" : "lazy"}
              fetchPriority={i === 0 ? "high" : undefined}
              decoding="async"
              draggable={false}
            />
          );
          return (
            <div
              key={s.src}
              role="group"
              aria-roledescription="slide"
              aria-label={`${i + 1} of ${count}`}
              aria-hidden={i !== index}
              className={cn("absolute inset-0 transition-opacity duration-700", i === index ? "opacity-100" : "pointer-events-none opacity-0")}
            >
              {s.href ? (
                <a href={s.href} target="_blank" rel="noopener noreferrer" tabIndex={i === index ? 0 : -1} className="block h-full w-full">
                  {img}
                </a>
              ) : (
                img
              )}
            </div>
          );
        })}
      </div>

      {count > 1 && (
        <>
          <button onClick={() => go(index - 1)} aria-label="Previous slide" className={cn(arrow, "left-2 sm:left-4")}>
            <ChevronLeft className="h-5 w-5" />
          </button>
          <button onClick={() => go(index + 1)} aria-label="Next slide" className={cn(arrow, "right-2 sm:right-4")}>
            <ChevronRight className="h-5 w-5" />
          </button>
          <div className="absolute bottom-2 left-1/2 z-10 flex -translate-x-1/2 gap-2 rounded-full bg-black/35 px-3 py-1.5 sm:bottom-4">
            {slides.map((s, i) => (
              <button
                key={s.src}
                onClick={() => setIndex(i)}
                aria-label={`Show slide ${i + 1}`}
                aria-current={i === index}
                className={cn("h-2.5 rounded-full transition-all", i === index ? "w-6 bg-accent" : "w-2.5 bg-white/70 hover:bg-white")}
              />
            ))}
          </div>
        </>
      )}
      {/* red and gold stripe, as on the banners */}
      <div className="flex h-1.5" aria-hidden>
        <span className="flex-1 bg-brand" />
        <span className="w-24 bg-accent sm:w-40" />
        <span className="w-12 bg-crimson sm:w-24" />
      </div>
    </section>
  );
}
