"use client";

import Link from "next/link";

import { DeadlineBadge } from "./DeadlineBadge";
import type { DashboardItem } from "@/lib/types";

export function DashboardTable({ items }: { items: DashboardItem[] }) {
  return (
    <table className="table">
      <thead>
        <tr>
          <th>Case Number</th>
          <th>Court</th>
          <th>Deadline</th>
          <th>Days Remaining</th>
          <th>Response Type</th>
          <th>Department</th>
          <th>Action</th>
        </tr>
      </thead>
      <tbody>
        {items.map((item) => (
          <tr key={item.judgment_id}>
            <td>{item.case_number ?? "—"}</td>
            <td>{item.court_name ?? "—"}</td>
            <td>{item.deadline_date ?? "—"}</td>
            <td><DeadlineBadge daysRemaining={item.working_days_remaining} /></td>
            <td>{item.response_type}</td>
            <td>{item.department}</td>
            <td>
              <Link href={`/judgments/${item.judgment_id}/verify`} className="btn">Open</Link>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
