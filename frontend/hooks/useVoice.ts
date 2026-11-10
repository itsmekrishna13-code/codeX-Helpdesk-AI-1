"use client";
import { useCallback, useEffect, useRef, useState } from "react";
import { transcribeAudio } from "@/lib/api";
import { TRANSCRIBE_ENABLED } from "@/lib/constants";
import { ApiError, toApiError } from "@/lib/errors";
import { stripMarkdown } from "@/lib/sanitize";
import type { Lang } from "@/types/chat";

const LOCALE: Record<Lang, string> = { en: "en-IN", hi: "hi-IN", mr: "mr-IN" };

/** Browser recogniser fallback: it must be told a language. Use the device language when it is Hindi or
 *  Marathi, otherwise Indian English (which also copes with Hinglish). */
function recognitionLocale(): string {
  const nav = (navigator.language || "en-IN").toLowerCase();
  if (nav.startsWith("hi")) return LOCALE.hi;
  if (nav.startsWith("mr")) return LOCALE.mr;
  return LOCALE.en;
}

interface ListenOpts {
  onResult: (text: string, isFinal: boolean) => void;
  onError?: (code: string) => void;
}

/* eslint-disable @typescript-eslint/no-explicitany */
// If the server endpoint turns out not to exist, stop trying it for the rest of the session.
let serverVoiceUnavailable = false;

const MAX_RECORD_MS = 30_000;
const NO_SPEECH_MS = 8_000; // give up if nobody speaks at all

/* eslint-disable @typescript-eslint/no-explicitany */
export function useVoice() {
  const [supported, setSupported] = useState(false);
  const [canSpeak, setCanSpeak] = useState(false);
  const [listening, setListening] = useState(false);
  const [transcribing, setTranscribing] = useState(false);
  const [speaking, setSpeaking] = useState(false);
  const rec = useRef<any>(null); // browser SpeechRecognition
  const media = useRef<MediaRecorder | null>(null); // server-side path
  const cleanup = useRef<() => void>(() => undefined);
  const hasBrowserSR = useRef(false);
  const hasRecorder = useRef(false);

  useEffect(() => {
    const w = window as any;
    hasBrowserSR.current = Boolean(w.SpeechRecognition || w.webkitSpeechRecognition);
    hasRecorder.current = Boolean((navigator as any).mediaDevices?.getUserMedia && typeof MediaRecorder !== "undefined");
    setSupported(hasBrowserSR.current || (TRANSCRIBE_ENABLED && hasRecorder.current));
    setCanSpeak(Boolean((window as any).speechSynthesis));
    return () => {
      rec.current?.abort?.();
      cleanup.current();
      window.speechSynthesis?.cancel();
    };
  }, []);

  // ---- Server path: record audio, stop on silence, send to /api/v1/transcribe (Whisper detects the language) ----
  const recordAndTranscribe = useCallback(async ({ onResult, onError }: ListenOpts) => {
    let stream: MediaStream;
    try {
      stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    } catch (e) {
      const errName = (e as DOMException)?.name === "NotAllowedError" ? "not-allowed" : "audio-capture";
      onError?.(errName);
      return;
    }

    const mime = ["audio/webm;codecs=opus", "audio/webm", "audio/mp4", "audio/ogg"].find((m) => MediaRecorder.isTypeSupported(m));
    const recorder = new MediaRecorder(stream, mime ? { mimeType: mime } : undefined);
    const chunks: Blob[] = [];
    let audioCtx: AudioContext | null = null;
    let raf = 0;
    const maxTimer = window.setTimeout(() => recorder.state === "recording" && recorder.stop(), MAX_RECORD_MS);

    const release = () => {
      window.clearTimeout(maxTimer);
      cancelAnimationFrame(raf);
      stream.getTracks().forEach((t) => t.stop());
      audioCtx?.close().catch(() => undefined);
      audioCtx = null;
    };
    cleanup.current = () => {
      if (recorder.state === "recording") recorder.stop();
      release();
    };

    // Silence detection: stop automatically a moment after the person finishes speaking.
    // Do NOT abort on short silence in the first 5 seconds.
    try {
      audioCtx = new AudioContext();
      const analyser = audioCtx.createAnalyser();
      analyser.fftSize = 1024;
      audioCtx.createMediaStreamSource(stream).connect(analyser);
      const buf = new Uint8Array(analyser.fftSize);
      const started = Date.now();
      let heard = false;
      let lastLoud = started;
      const tick = () => {
        if (recorder.state !== "recording") return;
        analyser.getByteTimeDomainData(buf);
        let peak = 0;
        for (let i = 0; i < buf.length; i++) peak = Math.max(peak, Math.abs(buf[i] - 128));
        const now = Date.now();
        if (peak > 14) {
          heard = true;
          lastLoud = now;
        }
        // CHANGED: only abort after 5000ms of silence, not before
        if ((heard && now - lastLoud > 5_000) || (!heard && now - started > NO_SPEECH_MS)) {
          recorder.stop();
          return;
        }
        raf = requestAnimationFrame(tick);
      };
      raf = requestAnimationFrame(tick);
    } catch {
      /* no AudioContext: the person taps the mic again to stop (30 s cap still applies) */
    }

    recorder.ondataavailable = (e) => e.data.size && chunks.push(e.data);
    recorder.onstop = async () => {
      release();
      setListening(false);
      const blob = new Blob(chunks, { type: recorder.mimeType || "audio/webm" });
      if (blob.size < 2000) return onError?.("no-speech");
      setTranscribing(true);
      try {
        const { text } = await transcribeAudio(blob);
        if (text?.trim()) onResult(text.trim(), true);
        else onError?.("no-speech");
      } catch (e) {
        const err = toApiError(e);
        if (err instanceof ApiError && err.code === "not_found") {
          serverVoiceUnavailable = true;
          onError?.("transcribe-unavailable");
        } else onError?.("transcribe-failed");
      } finally {
        setTranscribing(false);
      }
    };

    media.current = recorder;
    recorder.start();
    setListening(true);
  }, []);


  // ---- Browser path: Web Speech API (needs a language, so it uses the device language) ----
  const browserListen = useCallback(({ onResult, onError }: ListenOpts) => {
    const w = window as any;
    const Ctor = w.SpeechRecognition || w.webkitSpeechRecognition;
    if (!Ctor) return onError?.("language-not-supported");
    const r = new Ctor();
    let gotText = false;
    let failed = false;
    r.lang = recognitionLocale();
    r.interimResults = true;
    r.continuous = false;
    r.onresult = (e: any) => {
      gotText = true;
      let text = "";
      for (let i = 0; i < e.results.length; i++) text += e.results[i][0].transcript;
      onResult(text, e.results[e.results.length - 1].isFinal);
    };
    r.onerror = (e: any) => {
      failed = true;
      setListening(false);
      // MAP browser error codes to distinct user-facing messages
      const errorMap: Record<string, string> = {
        "no-speech": "I didn't catch that. Try again and speak clearly.",
        "audio-capture": "Mic not found. Please check your audio devices.",
        "not-allowed": "Permission denied. Please enable microphone access in Chrome settings.",
        "language-not-supported": "Language not supported. Please try English.",
        "network": "Network error. Please check your internet connection and try again.",
      };
      const code = e.error ?? "network";
      const message = errorMap[code] ?? "Speech recognition error. Try again.";
      // Log the raw error code for debugging
      console.error("SpeechRecognition error code:", code);
      onError?.(message);
    };
    r.onend = () => {
      setListening(false);
      if (!gotText && !failed) onError?.("no-speech");
    };
    rec.current = r;
    try {
      r.start();
      setListening(true);
    } catch {
      setListening(false);
    }
  }, []);

  const listen = useCallback(
    (opts: ListenOpts) => {
      if (TRANSCRIBE_ENABLED && hasRecorder.current && !serverVoiceUnavailable) void recordAndTranscribe(opts);
      else browserListen(opts);
    },
    [recordAndTranscribe, browserListen],
  );

  const stopListening = useCallback(() => {
    if (media.current?.state === "recording") media.current.stop();
    else rec.current?.stop?.();
  }, []);

  const speak = useCallback((markdown: string, lang: Lang) => {
    if (!("speechSynthesis" in window)) return;
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(stripMarkdown(markdown));
    u.lang = LOCALE[lang];
    u.onend = () => setSpeaking(false);
    u.onerror = () => setSpeaking(false);
    setSpeaking(true);
    window.speechSynthesis.speak(u);
  }, []);

  const stopSpeaking = useCallback(() => {
    window.speechSynthesis?.cancel();
    setSpeaking(false);
  }, []);

  return { supported, canSpeak, listening, transcribing, speaking, listen, stopListening, speak, stopSpeaking };
}