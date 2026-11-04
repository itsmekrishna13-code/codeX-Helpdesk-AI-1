import { NextResponse, type NextRequest } from "next/server";

const API = (process.env.API_URL_INTERNAL || process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000").replace(/\/$/, "");
const MOCK = process.env.NEXT_PUBLIC_USE_MOCK === "true";
const ALLOWED = new Set(["stats", "upload", "reindex"]); // only these backend admin routes are proxied

async function forward(req: NextRequest, ctx: { params: Promise<{ path: string[] }> }) {
  const { path } = await ctx.params; // params is async in Next.js 16
  const token = req.cookies.get("admin_token")?.value;
  if (!token) return NextResponse.json({ detail: "unauthorized" }, { status: 401 });

  const name = path.join("/");
  if (!ALLOWED.has(name)) return NextResponse.json({ detail: "not found" }, { status: 404 });

  if (MOCK) {
    if (name === "stats")
      return NextResponse.json({
        documents: 3,
        chunks: 148,
        last_indexed: new Date().toISOString(),
        items: [
          { title: "Admission Prospectus 2026-27", category: "Admissions", last_updated: "2026-06-01" },
          { title: "Fee Structure 2026-27", category: "Fees", last_updated: "2026-06-10" },
          { title: "Examination Circular", category: "Exams", last_updated: "2026-10-12" },
        ],
      });
    return NextResponse.json({ ok: true, chunks_added: 12 });
  }

  const init: RequestInit = { method: req.method, headers: { Authorization: `Bearer ${token}` }, cache: "no-store" };
  if (req.method === "POST" && name === "upload") {
    const incoming = await req.formData();
    const file = incoming.get("file");
    if (!(file instanceof File) || !file.name.toLowerCase().endsWith(".pdf") || file.size > 10 * 1024 * 1024)
      return NextResponse.json({ detail: "invalid file" }, { status: 400 });
    const out = new FormData();
    out.append("file", file);
    out.append("category", String(incoming.get("category") ?? "Other"));
    init.body = out;
  }

  try {
    const r = await fetch(`${API}/api/v1/admin/${name}`, init);
    return new NextResponse(await r.text(), { status: r.status, headers: { "Content-Type": r.headers.get("content-type") ?? "application/json" } });
  } catch {
    return NextResponse.json({ detail: "backend unreachable" }, { status: 502 });
  }
}

export const GET = forward;
export const POST = forward;
export const dynamic = "force-dynamic";
