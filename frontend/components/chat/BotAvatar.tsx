import { Sparkle } from "lucide-react";
import { cn } from "@/lib/utils";

/** Round assistant avatar used in the header pill, greeting and every reply. */
export function BotAvatar({ className }: { className?: string }) {
  return (
    <span aria-hidden className={cn("flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-[#12182B]", className)}>
      <Sparkle className="h-[55%] w-[55%] fill-accent text-accent" />
    </span>
  );
}
