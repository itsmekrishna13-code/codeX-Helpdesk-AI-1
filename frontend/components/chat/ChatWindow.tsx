"use client";
import { useEffect, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { ChatPanel } from "./ChatPanel";

/** Full-page version of the chat (/chat). Same panel as the floating widget. */
export function ChatWindow() {
  const router = useRouter();
  const params = useSearchParams();
  const [question, setQuestion] = useState<string | null>(params.get("q"));

  useEffect(() => {
    if (params.get("q")) router.replace("/chat"); // clean the address bar once the question is picked up
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <div className="mx-auto h-[calc(100dvh-var(--header-h))] max-w-3xl border-x border-line">
      <ChatPanel className="h-full" initialQuestion={question} onInitialConsumed={() => setQuestion(null)} />
    </div>
  );
}
