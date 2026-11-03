"use client";
import { Loader2, Mic, Square } from "lucide-react";
import { useLanguage } from "@/context/LanguageContext";
import { useVoice } from "@/hooks/useVoice";
import { useToast } from "@/components/ui/Toast";
import { cn } from "@/lib/utils";

interface Props {
  onStart: () => void;
  onTranscript: (text: string) => void;
  disabled?: boolean;
}

/** Speech-to-text via the browser's Web Speech API. Hidden where unsupported. Lazy-loaded by ChatInput.
 *  No language selector: the language is picked automatically (see useVoice). */
export default function VoiceButton({ onStart, onTranscript, disabled }: Props) {
  const { t } = useLanguage();
  const { toast } = useToast();
  const { supported, listening, transcribing, listen, stopListening } = useVoice();
  if (!supported) return null;

  return (
    <button
      type="button"
      disabled={disabled || transcribing}
      onClick={() => {
        if (listening) return stopListening();
        onStart();
        listen({
          onResult: (text) => onTranscript(text),
          onError: (code) => {
            if (code === "aborted") return;
            const key =
              code === "not-allowed" || code === "service-not-allowed" ? "voice.denied"
              : code === "network" ? "voice.network"
              : code === "no-speech" ? "voice.noSpeech"
              : code === "audio-capture" ? "voice.noMic"
              : code === "language-not-supported" ? "voice.lang"
              : code === "transcribe-unavailable" ? "voice.unavailable"
              : code === "transcribe-failed" ? "voice.failed"
              : "err.generic";
            toast(t(key), "error");
          },
        });
      }}
      aria-pressed={listening}
      aria-label={transcribing ? t("common.loading") : listening ? t("chat.voiceStop") : t("chat.voice")}
      title={listening ? t("chat.voiceStop") : t("chat.voice")}
      className={cn("flex h-10 w-10 shrink-0 items-center justify-center rounded-full text-muted hover:bg-sunken hover:text-ink disabled:opacity-50", listening && "bg-danger/15 text-danger")}
    >
      {transcribing ? <Loader2 className="h-5 w-5 animate-spin" /> : listening ? <Square className="h-4 w-4 fill-current" /> : <Mic className="h-5 w-5" />}
    </button>
  );
}
