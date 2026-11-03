"use client";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import { LogOut } from "lucide-react";
import { Button } from "@/components/ui/Button";
import { adminLogout, adminStats } from "@/lib/api";
import { toApiError } from "@/lib/errors";
import type { AdminStats } from "@/types/api";
import { IndexStatus } from "./IndexStatus";
import { UploadBox } from "./UploadBox";

export function AdminDashboard() {
  const router = useRouter();
  const [stats, setStats] = useState<AdminStats | null>(null);
  const [failed, setFailed] = useState(false);

  const load = useCallback(() => {
    setFailed(false);
    adminStats()
      .then(setStats)
      .catch((e) => {
        if (toApiError(e).code === "unauthorized") router.replace("/admin/login");
        else setFailed(true);
      });
  }, [router]);
  useEffect(load, [load]);

  async function logout() {
    await adminLogout().catch(() => undefined);
    router.replace("/admin/login");
  }

  return (
    <div className="mx-auto max-w-4xl px-4 py-12">
      <div className="mb-8 flex items-center justify-between gap-3">
        <h1 className="text-3xl font-bold tracking-tight">Admin</h1>
        <Button variant="secondary" size="sm" onClick={logout}><LogOut className="h-4 w-4" aria-hidden />Log out</Button>
      </div>
      <div className="grid gap-5 md:grid-cols-2">
        <UploadBox onUploaded={load} />
        <IndexStatus stats={stats} failed={failed} onRefresh={load} />
      </div>
    </div>
  );
}
