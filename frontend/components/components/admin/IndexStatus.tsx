"use client";
import { useState } from "react";
import { Button } from "@/components/ui/Button";
import { Modal } from "@/components/ui/Modal";
import { Skeleton } from "@/components/ui/Skeleton";
import { useToast } from "@/components/ui/Toast";
import { adminReindex } from "@/lib/api";
import type { AdminStats } from "@/types/api";

interface Props { stats: AdminStats | null; failed: boolean; onRefresh: () => void }

export function IndexStatus({ stats, failed, onRefresh }: Props) {
  const { toast } = useToast();
  const [confirm, setConfirm] = useState(false);
  const [busy, setBusy] = useState(false);

  async function reindex() {
    setBusy(true);
    try {
      await adminReindex();
      toast("Re-index finished.", "success");
      onRefresh();
    } catch {
      toast("Re-index failed. Try again.", "error");
    } finally {
      setBusy(false);
      setConfirm(false);
    }
  }

  return (
    <div className="rounded-2xl border border-line bg-surface p-5">
      <div className="flex items-start justify-between gap-3">
        <h2 className="font-semibold">Index status</h2>
        <Button variant="secondary" size="sm" onClick={() => setConfirm(true)}>Re-index all</Button>
      </div>

      {failed ? (
        <div role="alert" className="mt-4 text-sm">
          <p className="text-danger">Couldn&apos;t load the index status.</p>
          <Button className="mt-2" variant="secondary" size="sm" onClick={onRefresh}>Try again</Button>
        </div>
      ) : !stats ? (
        <div className="mt-4 space-y-2" aria-busy><Skeleton className="h-5 w-1/2" /><Skeleton className="h-5 w-1/3" /></div>
      ) : (
        <>
          <dl className="mt-4 grid grid-cols-2 gap-4 text-sm">
            <div><dt className="text-muted">Documents</dt><dd className="text-2xl font-bold tabular-nums">{stats.documents}</dd></div>
            <div><dt className="text-muted">Passages</dt><dd className="text-2xl font-bold tabular-nums">{stats.chunks}</dd></div>
          </dl>
          {!!stats.items?.length && (
            <div className="mt-4 overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="text-muted"><tr><th className="py-1.5 pr-3 font-medium">Title</th><th className="pr-3 font-medium">Category</th><th className="font-medium">Updated</th></tr></thead>
                <tbody>
                  {stats.items.map((d) => (
                    <tr key={d.title} className="border-t border-line"><td className="py-2 pr-3">{d.title}</td><td className="pr-3">{d.category ?? "–"}</td><td>{d.last_updated ?? "–"}</td></tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </>
      )}

      <Modal open={confirm} onClose={() => !busy && setConfirm(false)} title="Re-index all documents?">
        <p className="text-sm text-muted">This rebuilds the search index from the stored documents. Answers keep working meanwhile.</p>
        <div className="mt-5 flex justify-end gap-2">
          <Button variant="secondary" onClick={() => setConfirm(false)} disabled={busy}>Cancel</Button>
          <Button onClick={reindex} loading={busy}>Re-index</Button>
        </div>
      </Modal>
    </div>
  );
}
