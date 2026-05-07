"use client";

import type { ActionPlan } from "@/lib/types";

export function ActionPlanCard({ plan }: { plan: ActionPlan | null }) {
  if (!plan) return null;
  return (
    <div className="card">
      <div className="cardHeader">
        <div className="cardTitle">Action Plan</div>
      </div>
      <div className="cardBody">
        <p><strong>Category:</strong> {plan.response_category}</p>
        <p><strong>Nature:</strong> {plan.action_nature}</p>
        <p><strong>Department:</strong> {plan.responsible_department}</p>
        <p className="muted">{plan.generated_summary}</p>
      </div>
    </div>
  );
}
