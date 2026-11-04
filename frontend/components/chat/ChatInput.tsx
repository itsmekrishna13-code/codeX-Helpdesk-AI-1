"use client";
import dynamic from "next/dynamic";
import { useEffect, useLayoutEffect, useRef, useState, type KeyboardEvent } from "react";
import { ArrowUp, Square } from "lucide-react";
import { useLanguage } from "@/context/LanguageContext";
import { MAX_INPUT_CHARS } from "@/lib/constants";
import { containsSensitive } from "@/lib/sanitize";
import { cn } from "@/lib/utils";

// Voice code is only downloaded when the chat input renders on the client.
const VoiceButton = dynamic(() => import("./VoiceButton"), { ssr: false });

interface Props {
  onSend: (text: string) => void;
  onStop: () => void;
  busy: boolean;
  offline?: boolean;
}

export function ChatInput({ onSend, onStop, busy, offline }: Props) {
  const { t } = useLanguage();
  const [value, setValue] = useState("");
  const ref = useRef<HTMLTextAreaElement>(null);
  const voiceBase = useRef("");

  useLayoutEffect(() => {
    const el = ref.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = `${Math.min(el.scrollHeight, 160)}px`;
  }, [value]);

  useEffect(() => {
    if (window.matchMedia("(pointer: fine)").matches) ref.current?.focus(); // avoid popping the keyboard on phones
  }, []);

  const left = MAX_INPUT_CHARS - value.length;
  const sensitive = containsSensitive(value);
  const canSend = value.trim().length > 0 && !busy && !offline && !sensitive;

  function submit() {
    if (!canSend) return;
    onSend(value);
    setValue("");
  }

  function onKeyDown(e: KeyboardEvent<HTMLTextAreaElement>) {
    // isComposing: don't send while a Hindi/Marathi IME is still composing a word
    if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) {
      e.preventDefault();
      submit();
    }
  }

  return (
    <div>
      <div className={cn("flex items-end gap-1 rounded-[1.75rem] border bg-surface py-1.5 pl-5 pr-1.5 shadow-sm focus-within:ring-2 focus-within:ring-brand/30", sensitive ? "border-danger" : "border-line focus-within:border-brand")}>
        <textarea
          ref={ref}
          value={value}
          onChange={(e) => setValue(e.target.value.slice(0, MAX_INPUT_CHARS))}
          onKeyDown={onKeyDown}
          rows={1}
          maxLength={MAX_INPUT_CHARS}
          placeholder={t("chat.placeholder")}
          aria-label={t("chat.placeholder")}
          className="max-h-40 min-h-[2.5rem] flex-1 resize-none bg-transparent px-0 py-2 text-base placeholder:text-muted focus:outline-none"
        />
        <VoiceButton
          disabled={busy}
          onStart={() => { voiceBase.current = value; }}
          onTranscript={(text) => setValue(`${voiceBase.current} ${text}`.trim().slice(0, MAX_INPUT_CHARS))}
        />
        {busy ? (
          <button onClick={onStop} aria-label={t("chat.stop")} title={t("chat.stop")} className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-ink text-bg">
            <Square className="h-4 w-4 fill-current" />
          </button>
        ) : (
          <button onClick={submit} disabled={!canSend} aria-label={t("chat.send")} title={t("chat.send")} className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-brand text-on-brand disabled:bg-sunken disabled:text-muted">
            <ArrowUp className="h-5 w-5" />
          </button>
        )}
      </div>
      <div className="flex min-h-[1.25rem] justify-between gap-3 px-2 pt-1 text-xs">
        <span role="alert" className="text-danger">{sensitive ? t("chat.pii") : ""}</span>
        <span className={cn("ml-auto tabular-nums", left <= 50 ? "text-danger" : "text-muted")} aria-live="polite">
          {left <= 100 ? `${left} ${t("chat.charsLeft")}` : ""}
        </span>
      </div>
    </div>
  );
}
