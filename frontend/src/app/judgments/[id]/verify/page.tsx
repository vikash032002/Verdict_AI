"use client";

import { useEffect, useMemo, useState } from "react";
import { getJudgmentReview, verifyElement } from "@/lib/api";
import type { JudgmentReviewOut } from "@/lib/types";
import PDFViewer from "@/components/PDFViewer";
import ExtractedElementCard from "@/components/ExtractedElementCard";

export default function VerifyPage({ params }: { params: { id: string } }) {
  const [data, setData] = useState<JudgmentReviewOut | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busyId, setBusyId] = useState<number | null>(null);
  const [selectedElementId, setSelectedElementId] = useState<number | null>(null);
  const apiBase = useMemo(() => process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000", []);

  async function refresh() {
    setError(null);
    try {
      setData(await getJudgmentReview(params.id));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to load review");
    }
  }

  useEffect(() => {
    refresh();
  }, [params.id]);

  async function onAction(elementId: number, action: "approve" | "edit" | "reject", correctedValue?: string) {
    setBusyId(elementId);
    try {
      await verifyElement(params.id, { element_id: elementId, action, corrected_value: correctedValue });
      await refresh();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Verification failed");
    } finally {
      setBusyId(null);
    }
  }

  const selectedElement = data?.extracted_elements.find((element) => element.id === selectedElementId) ?? null;
  const selectedPage = selectedElement?.source_page ?? null;
  const highlights = (data?.extracted_elements ?? []).map((element) => ({
    id: element.id,
    page: element.source_page ?? 1,
    bbox: element.source_bbox as { x1: number; y1: number; x2: number; y2: number } | null,
    status: element.verification_status,
  }));

  return (
    <div className="space-y-4">
      <div className="flex items-start justify-between gap-4">
        <div>
          <h1 className="text-xl font-semibold">Verification</h1>
          <p className="text-sm text-slate-400">
            Judgment: <span className="font-mono text-slate-200">{params.id}</span> • API: {apiBase}
          </p>
        </div>
        <button
          className="rounded-md border border-slate-800 bg-slate-900 px-3 py-2 text-sm hover:bg-slate-800"
          type="button"
          onClick={refresh}
        >
          Refresh
        </button>
      </div>

      {error ? <div className="rounded-md border border-red-900 bg-red-950/40 p-3 text-sm">{error}</div> : null}

      {!data ? (
        <div className="text-sm text-slate-400">Loading…</div>
      ) : (
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
          <div className="rounded-lg border border-slate-800 bg-slate-900/40 p-3">
            <div className="mb-2 text-sm font-medium">PDF Viewer (prototype)</div>
            <PDFViewer
              fileUrl={data.pdf_url ? `${apiBase}${data.pdf_url}` : null}
              selectedPage={selectedPage}
              highlights={highlights}
            />
            <div className="mt-2 text-xs text-slate-400">
              Click an element to focus the PDF page and highlight its source bbox when available.
            </div>
          </div>
          <div className="rounded-lg border border-slate-800 bg-slate-900/40 p-3">
            <div className="mb-2 flex items-center justify-between">
              <div className="text-sm font-medium">Extracted Elements</div>
              <div className="text-xs text-slate-400">{data.extracted_elements.length} items</div>
            </div>
            <div className="space-y-2">
              {data.extracted_elements.map((el) => (
                <div key={el.id} onClick={() => setSelectedElementId(el.id)}>
                  <ExtractedElementCard element={el} busy={busyId === el.id} onAction={onAction} />
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

