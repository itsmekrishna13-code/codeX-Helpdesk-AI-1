"use client";
import { useCallback, useEffect, useState } from "react";
import { useLanguage } from "@/context/LanguageContext";
import { Button } from "@/components/ui/Button";
import { Skeleton } from "@/components/ui/Skeleton";
import { getAnalytics } from "@/lib/api";
import { toApiError } from "@/lib/errors";
import { categoryLabel } from "@/lib/i18n";
import type { AnalyticsData } from "@/types/notice";
import { ChartCard } from "./ChartCard";
import { StatCard } from "./StatCard";

const pct = (n: number) => `${Math.round(n * 100)}%`;

export function AnalyticsView() {
  const { t, lang } = useLanguage();
  const [data, setData] = useState<AnalyticsData | null>(null);
  const [failed, setFailed] = useState(false);
  const [missing, setMissing] = useState(false);

  const load = useCallback(() => {
    setFailed(false);
    setMissing(false);
    setData(null);
    getAnalytics()
      .then(setData)
      .catch((e) => (toApiError(e).code === "not_found" || toApiError(e).code === "unauthorized" ? setMissing(true) : setFailed(true)));
  }, []);
  useEffect(load, [load]);

  const rated = data ? data.feedback_up + data.feedback_down : 0;

  return (
    <div className="mx-auto max-w-5xl px-4 py-12">
      <h1 className="text-3xl font-bold tracking-tight">{t("analytics.title")}</h1>
      <p className="mb-8 mt-1 text-muted">{t("analytics.sub")}</p>

      {missing ? (
        <p className="rounded-2xl border border-line bg-surface p-5 text-muted">{t("analytics.noData")}</p>
      ) : failed ? (
        <div role="alert" className="rounded-2xl border border-danger/40 bg-danger/10 p-5">
          <p>{t("analytics.error")}</p>
          <Button className="mt-3" variant="secondary" size="sm" onClick={load}>{t("common.retry")}</Button>
        </div>
      ) : !data ? (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4" aria-busy role="status" aria-label={t("common.loading")}>
          {[0, 1, 2, 3].map((i) => <Skeleton key={i} className="h-28 rounded-2xl" />)}
        </div>
      ) : (
        <div className="space-y-4">
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <StatCard label={t("analytics.total")} value={data.total_questions.toLocaleString("en-IN")} />
            <StatCard label={t("analytics.unknown")} value={pct(data.unanswered_rate)} />
            <StatCard label={t("analytics.helpful")} value={rated ? pct(data.feedback_up / rated) : "–"} hint={rated ? `${data.feedback_up} / ${rated}` : undefined} />
            <StatCard label={t("analytics.accuracy")} value={typeof data.eval_accuracy === "number" ? pct(data.eval_accuracy) : "–"} />
          </div>
          {typeof data.avg_latency_ms === "number" && (
            <p className="text-sm text-muted">{t("analytics.latency")}: {(data.avg_latency_ms / 1000).toFixed(1)} s</p>
          )}
          <div className="grid gap-4 lg:grid-cols-2">
            <ChartCard title={t("analytics.daily")} data={data.daily.map((d) => ({ label: d.date.slice(8), value: d.count }))} empty={t("analytics.noData")} />
            <ChartCard title={t("analytics.categories")} data={data.by_category.map((c) => ({ label: categoryLabel(c.category, lang), value: c.count }))} orientation="horizontal" empty={t("analytics.noData")} />
          </div>
        </div>
      )}
    </div>
  );
}
