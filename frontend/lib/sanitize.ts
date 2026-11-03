// Input hygiene + XSS helpers. Rendering never uses dangerouslySetInnerHTML for user/bot text.
const CONTROL = /[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F]/g;

export function cleanInput(text: string, max: number): string {
  return text.replace(CONTROL, "").replace(/\r\n/g, "\n").replace(/\n{3,}/g, "\n\n").trim().slice(0, max);
}

/** Only absolute http(s) links are ever rendered as <a href>. Blocks javascript:, data:, etc. */
export function safeHref(url?: string | null): string | null {
  if (!url || !/^https?:\/\//i.test(url)) return null;
  try {
    new URL(url);
    return url;
  } catch {
    return null;
  }
}

const PHONE = /(?:\+?91[\s-]?)?\b[6-9]\d{9}\b/;
// Aadhaar-like 12 digits; years such as "2025 2026 2027" are excluded by the lookahead.
const AADHAAR = /\b(?!(?:19|20)\d{2})[2-9]\d{3}[\s-]?\d{4}[\s-]?\d{4}\b/;

/** Backend never indexes or logs personal data, so we also stop it at the door. */
export function containsSensitive(text: string): boolean {
  return PHONE.test(text) || AADHAAR.test(text);
}

export function stripMarkdown(md: string): string {
  return md
    .replace(/```[\s\S]*?```/g, " ")
    .replace(/[*_`#>|]/g, "")
    .replace(/\[([^\]]+)\]\([^)]+\)/g, "$1")
    .replace(/-{3,}/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}
