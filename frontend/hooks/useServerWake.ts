"use client";
import { useEffect, useState } from "react";
import { getHealth } from "@/lib/api";
import { sleep } from "@/lib/utils";

export type WakeState = "checking" | "waking" | "ready" | "down";

/** Free-tier hosts sleep. Ping /health on load; if it is slow, tell the user the server is waking up. */
export function useServerWake(): WakeState {
  const [state, setState] = useState<WakeState>("checking");

  useEffect(() => {
    let cancelled = false;
    const slowTimer = setTimeout(() => !cancelled && setState((s) => (s === "checking" ? "waking" : s)), 2500);

    (async () => {
      for (let attempt = 0; attempt < 8 && !cancelled; attempt++) {
        try {
          await getHealth(10000);
          if (!cancelled) setState("ready");
          return;
        } catch {
          await sleep(4000);
        }
      }
      if (!cancelled) setState("down");
    })();

    return () => {
      cancelled = true;
      clearTimeout(slowTimer);
    };
  }, []);

  return state;
}
