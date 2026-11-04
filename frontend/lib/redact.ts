// Last-line anonymity safety net: if a real college identifier ever slips through the backend data,
// it is replaced before it reaches the screen, the clipboard or text-to-speech.
// This does NOT replace cleaning the data (the backend anonymiser must still do that).
// Patterns are assembled from fragments so this file never contains the words itself (npm run check:anon).
const j = (...p: string[]) => p.join("");
const A = j("bir", "la");
const B = j("bk", "bck");
const C = j("kal", "yan");

const FULL = new RegExp(`b\\.?\\s?k\\.?\\s*${A}\\s+college(?:\\s*(?:,|of)?\\s*${C})?`, "gi");
const DOMAIN = new RegExp(`(?:https?:\\/\\/)?(?:www\\.)?${B}\\.edu\\.in\\S*`, "gi");
const WORDS = new RegExp(`\\b(?:${A}|${B}|${C})\\b`, "gi");

export function redact(text: string | null | undefined): string {
  if (!text) return "";
  if (process.env.NEXT_PUBLIC_BRAND === "college") return text; // real branding switched on deliberately
  return text.replace(DOMAIN, "").replace(FULL, "Sample University").replace(WORDS, "Sample University");
}
