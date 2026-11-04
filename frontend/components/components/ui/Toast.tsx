"use client";
import { createContext, useCallback, useContext, useMemo, useState, type ReactNode } from "react";
import { AlertCircle, CheckCircle2, Info } from "lucide-react";
import { cn, uid } from "@/lib/utils";

type Kind = "info" | "success" | "error";
interface Item { id: string; message: string; kind: Kind }
const Ctx = createContext<{ toast: (message: string, kind?: Kind) => void } | null>(null);

const icons = { info: Info, success: CheckCircle2, error: AlertCircle };

export function ToastProvider({ children }: { children: ReactNode }) {
  const [items, setItems] = useState<Item[]>([]);
  const toast = useCallback((message: string, kind: Kind = "info") => {
    const id = uid();
    setItems((p) => [...p.slice(-2), { id, message, kind }]);
    setTimeout(() => setItems((p) => p.filter((i) => i.id !== id)), 4000);
  }, []);
  const value = useMemo(() => ({ toast }), [toast]);

  return (
    <Ctx.Provider value={value}>
      {children}
      <div role="status" aria-live="polite" className="pointer-events-none fixed inset-x-0 bottom-4 z-[60] flex flex-col items-center gap-2 px-4">
        {items.map((i) => {
          const Icon = icons[i.kind];
          return (
            <div
              key={i.id}
              className={cn(
                "pointer-events-auto flex max-w-md animate-pop items-center gap-2.5 rounded-xl border border-line bg-surface px-4 py-3 text-sm shadow-lg",
                i.kind === "error" && "border-danger/50",
              )}
            >
              <Icon className={cn("h-4 w-4 shrink-0", i.kind === "error" ? "text-danger" : i.kind === "success" ? "text-ok" : "text-brand")} aria-hidden />
              {i.message}
            </div>
          );
        })}
      </div>
    </Ctx.Provider>
  );
}

export function useToast() {
  const c = useContext(Ctx);
  if (!c) throw new Error("ToastProvider missing");
  return c;
}
