"use client";
import { Trash2 } from "lucide-react";
import { useLanguage } from "@/context/LanguageContext";
import { cn, formatDate } from "@/lib/utils";
import type { Conversation } from "@/types/chat";
import { NewChatButton } from "./NewChatButton";

interface Props {
  items: Conversation[];
  activeId: string;
  onOpen: (id: string) => void;
  onDelete: (id: string) => void;
  onNew: () => void;
}

export function ChatHistorySidebar({ items, activeId, onOpen, onDelete, onNew }: Props) {
  const { t, lang } = useLanguage();
  return (
    <div className="flex h-full min-h-0 flex-col">
      <div className="flex items-center justify-between gap-2 px-4 pb-3 pt-4">
        <h2 className="text-sm font-semibold">{t("chat.history")}</h2>
        <NewChatButton onClick={onNew} />
      </div>
      <ul className="min-h-0 flex-1 overflow-y-auto px-2 pb-4">
        {items.length === 0 && <li className="px-2 py-3 text-sm text-muted">{t("chat.noHistory")}</li>}
        {items.map((c) => (
          <li key={c.id} className={cn("group flex items-center rounded-xl", c.id === activeId ? "bg-brand-soft" : "hover:bg-sunken")}>
            <button onClick={() => onOpen(c.id)} aria-current={c.id === activeId} className="min-w-0 flex-1 px-3 py-2.5 text-left">
              <span className="block truncate text-sm font-medium">{c.title || "…"}</span>
              <span className="block text-xs text-muted">{formatDate(new Date(c.updatedAt).toISOString(), lang)}</span>
            </button>
            <button onClick={() => onDelete(c.id)} aria-label={`${t("chat.delete")}: ${c.title}`} className="mr-1 rounded-lg p-2 text-muted opacity-100 hover:text-danger md:opacity-0 md:focus:opacity-100 md:group-hover:opacity-100">
              <Trash2 className="h-4 w-4" />
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
}
