"use client";
import { useCallback, useState } from "react";
import { KEYS, readRaw, writeRaw } from "@/lib/storage";
import { uid } from "@/lib/utils";

/** Which conversation is open. The conversation id doubles as the backend session_id. */
export function useSession() {
  const [activeId, setActive] = useState<string>("");
  const select = useCallback((id: string) => {
    setActive(id);
    writeRaw(KEYS.active, id);
  }, []);
  const restore = useCallback((valid: string[]): string => {
    const saved = readRaw(KEYS.active);
    const id = saved && valid.includes(saved) ? saved : uid();
    setActive(id);
    return id;
  }, []);
  return { activeId, select, restore };
}
