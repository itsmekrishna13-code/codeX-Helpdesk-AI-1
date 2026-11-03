import { Skeleton } from "@/components/ui/Skeleton";

export default function Loading() {
  return (
    <div className="mx-auto h-[calc(100dvh-var(--header-h))] max-w-3xl space-y-4 px-4 py-8" aria-busy role="status">
      <Skeleton className="h-8 w-1/2" />
      <Skeleton className="h-4 w-2/3" />
    </div>
  );
}
