import type { Lang } from "@/types/chat";

const MARATHI_MARKERS = /(आहे|आहेत|काय|कुठे|कधी|तुम्ही|आणि|नाही|करा|झाले|मिळेल|येईल|सुरू|आगामी|पाहता|कोणते)/;

/** Rough script-level detection (used by mock mode and read-aloud). The real backend detects the language itself. */
export function detectLanguage(text: string): Lang {
  if (/[\u0900-\u097F]/.test(text)) return MARATHI_MARKERS.test(text) ? "mr" : "hi";
  return "en";
}

const HINGLISH_MARKERS = /\b(kitni|kitna|kahan|kaise|kab|kya|hai|hain|milega|chahiye|batao|bataiye|karna|sakte|mera|meri|nahi|ke liye|ka|ki|ko)\b/i;

/** Roman-script Hindi ("SY ke fees kitni hai?"). Used by mock mode so the demo answers Hinglish in Hinglish. */
export function isHinglish(text: string): boolean {
  if (/[\u0900-\u097F]/.test(text)) return false;
  const hits = text.match(new RegExp(HINGLISH_MARKERS.source, "gi"));
  return (hits?.length ?? 0) >= 2;
}
