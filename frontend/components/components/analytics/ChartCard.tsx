import { cn } from "@/lib/utils";

interface Datum { label: string; value: number }
interface Props { title: string; data: Datum[]; orientation?: "vertical" | "horizontal"; empty: string }

/** Dependency-free bar chart. Values are real text in the DOM, so screen readers get them too. */
export function ChartCard({ title, data, orientation = "vertical", empty }: Props) {
  const max = Math.max(1, ...data.map((d) => d.value));
  return (
    <section className="rounded-2xl border border-line bg-surface p-5" aria-label={title}>
      <h2 className="mb-4 font-semibold">{title}</h2>
      {data.length === 0 ? (
        <p className="text-sm text-muted">{empty}</p>
      ) : orientation === "vertical" ? (
        <ul className="flex h-48 items-end gap-2">
          {data.map((d) => (
            <li key={d.label} className="flex h-full min-w-0 flex-1 flex-col justify-end text-center">
              <span className="mb-1 text-xs tabular-nums text-muted">{d.value}</span>
              <span className="block w-full rounded-t-md bg-brand" style={{ height: `${Math.max(4, (d.value / max) * 100)}%` }} />
              <span className="mt-1.5 truncate text-xs text-muted">{d.label}</span>
            </li>
          ))}
        </ul>
      ) : (
        <ul className="space-y-3">
          {data.map((d) => (
            <li key={d.label}>
              <div className="mb-1 flex justify-between text-sm">
                <span>{d.label}</span>
                <span className="tabular-nums text-muted">{d.value}</span>
              </div>
              <div className="h-2 overflow-hidden rounded-full bg-sunken">
                <div className={cn("h-full rounded-full bg-accent")} style={{ width: `${(d.value / max) * 100}%` }} />
              </div>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
