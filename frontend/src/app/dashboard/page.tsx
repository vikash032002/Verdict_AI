"use client";

import { useEffect, useMemo, useState } from "react";
import { getDashboard } from "@/lib/api";
import type { DashboardResponse } from "@/lib/types";
import DeadlineBadge from "@/components/DeadlineBadge";

export default function DashboardPage() {
  const [data, setData] = useState<DashboardResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const apiBase = useMemo(() => process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000", []);

  async function refresh() {
    setError(null);
    try {
      setData(await getDashboard());
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to load dashboard");
    }
  }

  useEffect(() => {
    refresh();
  }, []);

  return (
    <div className="space-y-4">
      <div className="flex items-start justify-between gap-4">
        <div>
          <h1 className="text-xl font-semibold">Verified Dashboard</h1>
          <p className="text-sm text-slate-400">Shows only verified action plans. API: {apiBase}</p>
        </div>
        <button
          className="rounded-md border border-slate-800 bg-slate-900 px-3 py-2 text-sm hover:bg-slate-800"
          onClick={refresh}
          type="button"
        >
          Refresh
        </button>
      </div>

      {error ? <div className="rounded-md border border-red-900 bg-red-950/40 p-3 text-sm">{error}</div> : null}

      {!data ? (
        <div className="text-sm text-slate-400">Loading…</div>
      ) : data.items.length === 0 ? (
        <div className="rounded-md border border-slate-800 bg-slate-900/40 p-4 text-sm text-slate-300">
          No verified items yet. Upload a PDF and verify extracted elements to populate the dashboard.
        </div>
      ) : (
        <div className="overflow-hidden rounded-lg border border-slate-800">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-900/50 text-slate-300">
              <tr>
                <th className="px-3 py-2">Case</th>
                <th className="px-3 py-2">Court</th>
                <th className="px-3 py-2">Deadline</th>
                <th className="px-3 py-2">Days</th>
                <th className="px-3 py-2">Category</th>
                <th className="px-3 py-2">Dept</th>
                <th className="px-3 py-2">Summary</th>
              </tr>
            </thead>
            <tbody>
              {data.items.map((it) => (
                <tr key={it.judgment_id} className="border-t border-slate-800">
                  <td className="px-3 py-2">
                    <div className="font-medium">{it.case_number ?? it.judgment_id}</div>
                    <a className="text-xs text-slate-400 hover:text-white" href={`/judgments/${it.judgment_id}/verify`}>
                      Open
                    </a>
                  </td>
                  <td className="px-3 py-2">{it.court_name ?? "—"}</td>
                  <td className="px-3 py-2">
                    <DeadlineBadge daysRemaining={it.working_days_remaining} />
                    <span className="ml-2">{it.deadline_date ?? "—"}</span>
                  </td>
                  <td className="px-3 py-2">{it.working_days_remaining ?? "—"}</td>
                  <td className="px-3 py-2">{it.response_type}</td>
                  <td className="px-3 py-2">{it.department}</td>
                  <td className="px-3 py-2 text-slate-300">{it.action_summary}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

