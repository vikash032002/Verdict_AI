"use client";

import { useMemo, useState } from "react";
import type { JudgmentReviewElement } from "@/lib/types";

function confidenceColor(conf: number) {
  if (conf >= 0.8) return "border-emerald-900 bg-emerald-950/30 text-emerald-200";
  if (conf >= 0.5) return "border-amber-900 bg-amber-950/30 text-amber-200";
  return "border-red-900 bg-red-950/40 text-red-200";
}

export default function ExtractedElementCard({
  element,
  busy,
  onAction
}: {
  element: JudgmentReviewElement;
  busy: boolean;
  onAction: (elementId: number, action: "approve" | "edit" | "reject", correctedValue?: string) => Promise<void>;
}) {
  const [editing, setEditing] = useState(false);
  const [value, setValue] = useState(element.verified_value ?? element.extracted_value);

  const conf = useMemo(() => Math.max(0, Math.min(1, element.confidence_score ?? 0)), [element.confidence_score]);

  return (
    <div className="rounded-md border border-slate-800 bg-slate-950/30 p-3">
      <div className="flex items-start justify-between gap-3">
        <div>
          <div className="text-xs text-slate-400">{element.element_type}</div>
          <div className="mt-1 whitespace-pre-wrap text-sm text-slate-100">
            {editing ? (
              <textarea
                className="min-h-[90px] w-full rounded-md border border-slate-800 bg-slate-950 p-2 text-sm"
                value={value}
                onChange={(e) => setValue(e.target.value)}
              />
            ) : (
              value
            )}
          </div>
          {element.source_quote ? (
            <div className="mt-2 text-xs italic text-slate-400">“{element.source_quote}”</div>
          ) : null}
        </div>
        <div className={`shrink-0 rounded-full border px-2 py-0.5 text-xs ${confidenceColor(conf)}`}>
          {(conf * 100).toFixed(0)}%
        </div>
      </div>

      <div className="mt-3 flex flex-wrap gap-2">
        <button
          disabled={busy}
          className="rounded-md border border-slate-800 bg-slate-900 px-2 py-1 text-xs hover:bg-slate-800 disabled:opacity-50"
          type="button"
          onClick={() => onAction(element.id, "approve")}
        >
          Approve
        </button>
        <button
          disabled={busy}
          className="rounded-md border border-slate-800 bg-slate-900 px-2 py-1 text-xs hover:bg-slate-800 disabled:opacity-50"
          type="button"
          onClick={() => setEditing((v) => !v)}
        >
          {editing ? "Cancel" : "Edit"}
        </button>
        {editing ? (
          <button
            disabled={busy}
            className="rounded-md border border-slate-800 bg-slate-900 px-2 py-1 text-xs hover:bg-slate-800 disabled:opacity-50"
            type="button"
            onClick={async () => {
              await onAction(element.id, "edit", value);
              setEditing(false);
            }}
          >
            Save Edit
          </button>
        ) : null}
        <button
          disabled={busy}
          className="rounded-md border border-slate-800 bg-slate-900 px-2 py-1 text-xs hover:bg-slate-800 disabled:opacity-50"
          type="button"
          onClick={() => onAction(element.id, "reject")}
        >
          Reject
        </button>
        <div className="ml-auto text-xs text-slate-500">{element.verification_status}</div>
      </div>
    </div>
  );
}

