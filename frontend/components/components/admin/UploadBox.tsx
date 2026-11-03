"use client";
import { useRef, useState, type DragEvent } from "react";
import { FileUp } from "lucide-react";
import { Button } from "@/components/ui/Button";
import { useToast } from "@/components/ui/Toast";
import { adminUpload } from "@/lib/api";
import { ADMIN_CATEGORIES, MAX_PDF_MB } from "@/lib/constants";
import { toApiError } from "@/lib/errors";
import { cn } from "@/lib/utils";

export function UploadBox({ onUploaded }: { onUploaded: () => void }) {
  const { toast } = useToast();
  const input = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File | null>(null);
  const [category, setCategory] = useState<string>(ADMIN_CATEGORIES[0].value);
  const [busy, setBusy] = useState(false);
  const [drag, setDrag] = useState(false);
  const [error, setError] = useState<string | null>(null);

  function pick(f?: File | null) {
    setError(null);
    if (!f) return;
    const isPdf = f.type === "application/pdf" || f.name.toLowerCase().endsWith(".pdf");
    if (!isPdf) return setError("Only PDF files are allowed.");
    if (f.size > MAX_PDF_MB * 1024 * 1024) return setError(`File is larger than ${MAX_PDF_MB} MB.`);
    setFile(f);
  }
  const onDrop = (e: DragEvent) => { e.preventDefault(); setDrag(false); pick(e.dataTransfer.files[0]); };

  async function upload() {
    if (!file) return;
    setBusy(true);
    try {
      const r = await adminUpload(file, category);
      toast(r.duplicate ? "This PDF was already indexed. Nothing changed." : `Indexed${r.chunks_added ? `: ${r.chunks_added} passages added` : ""}.`, "success");
      setFile(null);
      if (input.current) input.current.value = "";
      onUploaded();
    } catch (e) {
      const err = toApiError(e);
      if (err.code === "unauthorized") window.location.assign("/admin/login");
      else setError("Upload failed. Check the file and try again.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="rounded-2xl border border-line bg-surface p-5">
      <h2 className="font-semibold">Upload a document</h2>
      <p className="mt-1 text-sm text-muted">The bot reads the PDF and starts answering from it right away.</p>

      <div
        onDragOver={(e) => { e.preventDefault(); setDrag(true); }}
        onDragLeave={() => setDrag(false)}
        onDrop={onDrop}
        className={cn("mt-4 flex flex-col items-center rounded-xl border-2 border-dashed px-4 py-8 text-center", drag ? "border-brand bg-brand-soft" : "border-line")}
      >
        <FileUp className="h-6 w-6 text-muted" aria-hidden />
        <p className="mt-2 text-sm">{file ? file.name : "Drag a PDF here"}</p>
        <Button variant="secondary" size="sm" className="mt-3" onClick={() => input.current?.click()}>Choose file</Button>
        <input ref={input} type="file" accept="application/pdf,.pdf" className="sr-only" aria-label="PDF file" onChange={(e) => pick(e.target.files?.[0])} />
      </div>

      <label className="mt-4 block text-sm font-medium" htmlFor="cat">Category</label>
      <select id="cat" value={category} onChange={(e) => setCategory(e.target.value)} className="mt-1.5 h-11 w-full rounded-xl border border-line bg-surface px-3">
        {ADMIN_CATEGORIES.map((c) => <option key={c.value} value={c.value}>{c.label}</option>)}
      </select>

      {error && <p role="alert" className="mt-3 text-sm text-danger">{error}</p>}
      <Button className="mt-4 w-full" onClick={upload} disabled={!file} loading={busy}>Upload and index</Button>
    </div>
  );
}
