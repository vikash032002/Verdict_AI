"use client";

import { useMemo, useState } from "react";
import { Document, Page, pdfjs } from "react-pdf";

pdfjs.GlobalWorkerOptions.workerSrc = `//unpkg.com/pdfjs-dist@${pdfjs.version}/build/pdf.worker.min.mjs`;

type Highlight = {
  id: number;
  page: number;
  bbox: { x1: number; y1: number; x2: number; y2: number } | null;
  status: string;
};

export default function PDFViewer({
  fileUrl,
  selectedPage,
  highlights,
}: {
  fileUrl: string | null;
  selectedPage?: number | null;
  highlights?: Highlight[];
}) {
  const [numPages, setNumPages] = useState(0);
  const pageToRender = selectedPage && selectedPage > 0 ? selectedPage : 1;
  const activeHighlights = useMemo(
    () => (highlights ?? []).filter((h) => h.page === pageToRender && h.bbox),
    [highlights, pageToRender]
  );

  function colorForStatus(status: string) {
    if (status === "approved" || status === "edited") return "rgba(34,197,94,0.35)";
    if (status === "rejected") return "rgba(239,68,68,0.35)";
    return "rgba(250,204,21,0.35)";
  }

  return (
    <div className="rounded-md border border-slate-800 bg-slate-950/40 p-3">
      {!fileUrl ? (
        <div className="flex items-center justify-center p-6 text-sm text-slate-400">No PDF available.</div>
      ) : (
        <Document file={fileUrl} onLoadSuccess={({ numPages }) => setNumPages(numPages)}>
          <div style={{ position: "relative", display: "inline-block" }}>
            <Page pageNumber={Math.min(pageToRender, Math.max(numPages, 1))} width={520} />
            {activeHighlights.map((h) => (
              <div
                key={h.id}
                style={{
                  position: "absolute",
                  left: `${h.bbox!.x1}%`,
                  top: `${h.bbox!.y1}%`,
                  width: `${Math.max(h.bbox!.x2 - h.bbox!.x1, 1)}%`,
                  height: `${Math.max(h.bbox!.y2 - h.bbox!.y1, 1)}%`,
                  background: colorForStatus(h.status),
                  border: "1px solid rgba(255,255,255,0.5)",
                }}
              />
            ))}
          </div>
        </Document>
      )}
    </div>
  );
}

