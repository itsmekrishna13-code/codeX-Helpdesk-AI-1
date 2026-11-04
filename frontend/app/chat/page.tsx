import type { Metadata } from "next";
import { Suspense } from "react";
import { ChatWindow } from "@/components/chat/ChatWindow";
import { Skeleton } from "@/components/ui/Skeleton";

export const metadata: Metadata = { title: "Ask the helpdesk" };

export default function ChatPage() {
  return (
    <Suspense fallback={<div className="mx-auto max-w-3xl px-4 py-8"><Skeleton className="h-10 w-full" /></div>}>
      <ChatWindow />
    </Suspense>
  );
}
