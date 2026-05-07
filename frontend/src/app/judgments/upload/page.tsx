"use client";

import { useMemo, useState } from "react";
import { uploadJudgment } from "@/lib/api";

export default function UploadPage() {
  const [file, setFile] = useState<File | null>(null);
  const [status, setStatus] = useState<string>("");
  const [busy, setBusy] = useState(false);
  const apiBase = useMemo(() => process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000", []);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!file) return;
    setBusy(true);
    setStatus("");
    try {
      const res = await uploadJudgment(file);
      setStatus(`Uploaded. Judgment id: ${res.judgment_id}`);
      window.location.href = `/judgments/${res.judgment_id}/verify`;
    } catch (err) {
      setStatus(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-semibold">Upload Judgment PDF</h1>
        <p className="text-sm text-slate-400">Backend: {apiBase} (`POST /api/judgments/upload`)</p>
      </div>

      <form onSubmit={onSubmit} className="space-y-3 rounded-lg border border-slate-800 bg-slate-900/40 p-4">
        <input
          type="file"
          accept="application/pdf"
          onChange={(e) => setFile(e.target.files?.[0] ?? null)}
          className="block w-full text-sm text-slate-200 file:mr-4 file:rounded-md file:border-0 file:bg-slate-800 file:px-3 file:py-2 file:text-sm file:text-slate-100 hover:file:bg-slate-700"
        />
        <button
          type="submit"
          disabled={!file || busy}
          className="rounded-md border border-slate-800 bg-slate-900 px-3 py-2 text-sm hover:bg-slate-800 disabled:opacity-50"
        >
          {busy ? "Processing…" : "Upload + Extract"}
        </button>
        {status ? <div className="text-sm text-slate-300">{status}</div> : null}
        <div className="text-xs text-slate-400">
          Note: OCR requires local Tesseract + Poppler (for `pdf2image`) if the PDF is scanned.
        </div>
      </form>
    </div>
  );
}

