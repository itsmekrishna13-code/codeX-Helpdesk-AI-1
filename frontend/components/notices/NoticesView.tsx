"use client";
import { useCallback, useEffect, useMemo, useState } from "react";
import { useLanguage } from "@/context/LanguageContext";
import { Button } from "@/components/ui/Button";
import { Skeleton } from "@/components/ui/Skeleton";
import { getNotices } from "@/lib/api";
import type { Notice } from "@/types/notice";
import { NoticeCard } from "./NoticeCard";
import { NoticeFilter } from "./NoticeFilter";

export function NoticesView() {
  const { t } = useLanguage();
  const [items, setItems] = useState<Notice[] | null>(null);
  const [failed, setFailed] = useState(false);
  const [cat, setCat] = useState<string | null>(null);

  const load = useCallback(() => {
    setFailed(false);
    setItems(null);
    getNotices().then(setItems).catch(() => setFailed(true));
  }, []);
  useEffect(load, [load]);

  const categories = useMemo(() => Array.from(new Set((items ?? []).map((n) => n.category))), [items]);
  const shown = useMemo(
    () => (items ?? []).filter((n) => !cat || n.category === cat).sort((a, b) => +new Date(b.date) - +new Date(a.date)),
    [items, cat],
  );

  return (
    <div className="mx-auto max-w-3xl px-4 py-12">
      <h1 className="text-3xl font-bold tracking-tight">{t("notices.title")}</h1>
      <p className="mb-6 mt-1 text-muted">{t("notices.sub")}</p>

      {failed ? (
        <div role="alert" className="rounded-2xl border border-danger/40 bg-danger/10 p-5">
          <p>{t("notices.error")}</p>
          <Button className="mt-3" variant="secondary" size="sm" onClick={load}>{t("common.retry")}</Button>
        </div>
      ) : items === null ? (
        <div className="space-y-3" aria-busy role="status" aria-label={t("common.loading")}>
          {[0, 1, 2, 3].map((i) => <Skeleton key={i} className="h-20 w-full rounded-2xl" />)}
        </div>
      ) : (
        <>
          <NoticeFilter categories={categories} value={cat} onChange={setCat} />
          {shown.length === 0 ? (
            <p className="mt-8 text-muted">{t("notices.empty")}</p>
          ) : (
            <ul className="mt-5 space-y-3">{shown.map((n) => <NoticeCard key={n.id} notice={n} />)}</ul>
          )}
        </>
      )}
    </div>
  );
}
