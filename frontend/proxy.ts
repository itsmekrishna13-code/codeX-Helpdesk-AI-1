import { NextResponse, type NextRequest } from "next/server";

// Next.js 16: this file is proxy.ts (formerly middleware.ts).
// Admin pages: no session cookie -> /admin/login. Real authorisation still happens on the backend for every call.
export function proxy(req: NextRequest) {
  const { pathname } = req.nextUrl;
  const hasSession = Boolean(req.cookies.get("admin_token")?.value);
  const isLogin = pathname === "/admin/login";

  if (!hasSession && !isLogin) return NextResponse.redirect(new URL("/admin/login", req.url));
  if (hasSession && isLogin) return NextResponse.redirect(new URL("/admin", req.url));
  return NextResponse.next();
}

export const config = { matcher: ["/admin", "/admin/:path*"] };
