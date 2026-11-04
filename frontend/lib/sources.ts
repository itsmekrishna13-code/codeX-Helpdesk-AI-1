import type { Source } from "@/types/chat";

const str = (v: unknown): string | null => (typeof v === "string" && v.trim() ? v : null);

/**
 * The backend may return full retrieved chunks ({id, content, category}) rather than clean source entries.
 * Keep only citation fields, tolerate missing titles, and collapse duplicates (4 chunks of one PDF = 1 card).
 */
export function normalizeSources(raw: unknown): Source[] {
  if (!Array.isArray(raw)) return [];
  const seen = new Set<string>();
  const out: Source[] = [];
  for (const item of raw) {
    if (!item || typeof item !== "object") continue;
    const s = item as Record<string, unknown>;
    const title = str(s.title) ?? str(s.document_title) ?? str(s.source) ?? "";
    const category = str(s.category);
    const key = `${title}|${category ?? ""}`.toLowerCase();
    if (seen.has(key)) continue;
    seen.add(key);
    out.push({
      title,
      category,
      link: str(s.link) ?? str(s.source_link),
      last_updated: str(s.last_updated),
      page: typeof s.page === "number" ? s.page : null,
    });
  }
  return out;
}
