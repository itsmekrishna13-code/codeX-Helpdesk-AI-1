"use client";
import { useEffect, useRef } from "react";
import { CloudOff, Loader2, ServerCrash } from "lucide-react";
import { useLanguage } from "@/context/LanguageContext";
import { useOnlineStatus } from "@/hooks/useOnlineStatus";
import { useServerWake } from "@/hooks/useServerWake";
import { useToast } from "@/components/ui/Toast";

/** Offline toast + "server is waking up" notice for free-tier cold starts. */
export function StatusBanner() {
  const { t } = useLanguage();
  const { toast } = useToast();
  const online = useOnlineStatus();
  const wake = useServerWake();
  const wasOffline = useRef(false);

  useEffect(() => {
    if (!online) { wasOffline.current = true; toast(t("status.offline"), "error"); }
    else if (wasOffline.current) { wasOffline.current = false; toast(t("status.online"), "success"); }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [online]);

  let msg: string | null = null;
  let Icon = Loader2;
  if (!online) { msg = t("status.offline"); Icon = CloudOff; }
  else if (wake === "waking") msg = t("status.waking");
  else if (wake === "down") { msg = t("status.down"); Icon = ServerCrash; }
  if (!msg) return null;

  return (
    <div role="status" className="fixed inset-x-0 z-30 flex justify-center px-3 pt-2" style={{ top: "var(--sticky-h)" }}>
      <div className="flex max-w-xl items-center gap-2 rounded-xl border border-accent/60 bg-accent-soft px-4 py-2 text-sm shadow">
        <Icon className={wake === "waking" && online ? "h-4 w-4 animate-spin" : "h-4 w-4"} aria-hidden />
        {msg}
      </div>
    </div>
  );
}
