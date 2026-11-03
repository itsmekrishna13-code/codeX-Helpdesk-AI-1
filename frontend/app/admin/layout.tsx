import type { Metadata } from "next";
import type { ReactNode } from "react";

// Route protection is enforced in middleware.ts (no cookie -> redirect to /admin/login).
export const metadata: Metadata = { title: "Admin", robots: { index: false, follow: false } };

export default function AdminLayout({ children }: { children: ReactNode }) {
  return <>{children}</>;
}
