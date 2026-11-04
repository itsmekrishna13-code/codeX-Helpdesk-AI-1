import { NextResponse, type NextRequest } from "next/server";

const API = (process.env.API_URL_INTERNAL || process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000").replace(/\/$/, "");
const MOCK = process.env.NEXT_PUBLIC_USE_MOCK === "true";

// Login: verify the token against the backend, then keep it in an httpOnly cookie (JS can never read it).
export async function POST(req: NextRequest) {
  const { token } = (await req.json().catch(() => ({}))) as { token?: string };
  if (!token || token.length > 256) return NextResponse.json({ ok: false }, { status: 401 });

  if (!MOCK) {
    try {
      const r = await fetch(`${API}/api/v1/admin/stats`, { headers: { Authorization: `Bearer ${token}` }, cache: "no-store" });
      if (r.status === 401 || r.status === 403) return NextResponse.json({ ok: false }, { status: 401 });
      if (!r.ok) return NextResponse.json({ ok: false }, { status: 502 });
    } catch {
      return NextResponse.json({ ok: false }, { status: 502 });
    }
  }

  const res = NextResponse.json({ ok: true });
  res.cookies.set("admin_token", token, {
    httpOnly: true,
    secure: process.env.NODE_ENV === "production",
    sameSite: "strict",
    path: "/",
    maxAge: 60 * 60 * 8,
  });
  return res;
}

export async function DELETE() {
  const res = NextResponse.json({ ok: true });
  res.cookies.set("admin_token", "", { path: "/", maxAge: 0 });
  return res;
}
