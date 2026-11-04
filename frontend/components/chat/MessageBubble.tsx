"use client";
import { memo } from "react";
import { AlertCircle, Volume2, VolumeX } from "lucide-react";
import { useLanguage } from "@/context/LanguageContext";
import { useVoice } from "@/hooks/useVoice";
import { detectLanguage } from "@/lib/lang";
import { errorKey } from "@/lib/i18n";
import { redact } from "@/lib/redact";
import { cn } from "@/lib/utils";
import type { Message, Rating } from "@/types/chat";
import { BotAvatar } from "./BotAvatar";
import { CopyButton } from "./CopyButton";
import { FeedbackButtons } from "./FeedbackButtons";
import { FollowUpChips } from "./FollowUpChips";
import { RetryButton } from "./RetryButton";
import { SourceCard } from "./SourceCard";
import { StreamingText } from "./StreamingText";
import { TypingIndicator } from "./TypingIndicator";

interface Props {
  message: Message;
  showFollowUps: boolean;
  onRetry: () => void;
  onRate: (id: string, r: Rating) => void;
  onFollowUp: (q: string) => void;
}

function Confidence({ value }: { value: number }) {
  const { t } = useLanguage();
  const level = value >= 0.75 ? 3 : value >= 0.5 ? 2 : 1;
  const label = level === 3 ? t("chat.confHigh") : level === 2 ? t("chat.confMed") : t("chat.confLow");
  return (
    <span className="inline-flex items-center gap-1.5 text-xs text-muted" title={`${Math.round(value * 100)}%`}>
      {t("chat.conf")}
      <span className="flex gap-0.5" aria-hidden>
        {[1, 2, 3].map((i) => (
          <span key={i} className={cn("h-1.5 w-3 rounded-full", i <= level ? "bg-accent" : "bg-line")} />
        ))}
      </span>
      {label}
    </span>
  );
}

function SpeakButton({ text }: { text: string }) {
  const { t } = useLanguage();
  const { canSpeak, speaking, speak, stopSpeaking } = useVoice();
  if (!canSpeak) return null;
  return (
    <button onClick={() => (speaking ? stopSpeaking() : speak(text, detectLanguage(text)))} aria-pressed={speaking} aria-label={speaking ? t("chat.stopListen") : t("chat.listen")} title={speaking ? t("chat.stopListen") : t("chat.listen")} className="rounded-lg p-2 text-muted hover:bg-sunken hover:text-ink">
      {speaking ? <VolumeX className="h-4 w-4" /> : <Volume2 className="h-4 w-4" />}
    </button>
  );
}

function MessageBubbleBase({ message: m, showFollowUps, onRetry, onRate, onFollowUp }: Props) {
  const { t } = useLanguage();

  if (m.role === "user") {
    return (
      <div className="flex justify-end">
        <p className="max-w-[80%] whitespace-pre-wrap break-words rounded-[1.25rem] bg-brand px-5 py-3 text-on-brand">{m.content}</p>
      </div>
    );
  }

  const waiting = m.pending && !m.content;
  const done = !m.pending && !m.error;

  const time = new Date(m.createdAt).toLocaleTimeString("en-IN", { hour: "numeric", minute: "2-digit", hour12: true }).toUpperCase();

  return (
    <div className="flex max-w-3xl flex-col gap-1.5">
      <span className="w-fit rounded-md border border-line bg-surface px-2 py-0.5 text-xs text-muted">{t("chat.agent")} {time}</span>
      <div className="flex gap-3">
        <BotAvatar className="mt-0.5" />
        <div className="flex min-w-0 flex-1 flex-col gap-3">
      {waiting && <TypingIndicator />}
      {m.content && (done && m.isFallback ? (
        // Guardrail answer from the backend ("I don't have this, contact helpdesk: ...") shown as a notice
        <div className="rounded-xl border border-accent/60 bg-accent-soft px-4 py-3">
          <StreamingText text={m.content} />
        </div>
      ) : (
        <StreamingText text={m.content} streaming={m.pending} />
      ))}

      {m.error && (
        <div role="alert" className="flex flex-wrap items-center gap-3 rounded-xl border border-danger/40 bg-danger/10 px-4 py-3 text-sm">
          <AlertCircle className="h-4 w-4 shrink-0 text-danger" aria-hidden />
          <span className="min-w-0 flex-1">{t(errorKey(m.error))}</span>
          <RetryButton onClick={onRetry} />
        </div>
      )}

      {done && !m.isFallback && !!m.sources?.length && (
        <section aria-label={t("chat.sources")}>
          <h3 className="mb-1.5 text-xs font-medium text-muted">{t("chat.sources")}</h3>
          <ul className="grid gap-2">
            {m.sources.map((s, i) => (
              <li key={`${s.title}-${i}`} className="min-w-0">
                <SourceCard source={s} />
              </li>
            ))}
          </ul>
        </section>
      )}

      {done && m.content && (
        <div className="-ml-2 flex flex-wrap items-center gap-x-2">
          <CopyButton text={redact(m.content)} />
          <SpeakButton text={redact(m.content)} />
          {!m.isFallback && <FeedbackButtons rating={m.rating} onRate={(r) => onRate(m.id, r)} />}
          {!m.isFallback && typeof m.confidence === "number" && <span className="ml-auto pr-1"><Confidence value={m.confidence} /></span>}
        </div>
      )}

      {done && showFollowUps && m.followUps && <FollowUpChips items={m.followUps} onPick={onFollowUp} />}
        </div>
      </div>
    </div>
  );
}

export const MessageBubble = memo(MessageBubbleBase);
