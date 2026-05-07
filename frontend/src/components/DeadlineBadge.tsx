export default function DeadlineBadge({ daysRemaining }: { daysRemaining: number | null }) {
  if (daysRemaining === null) {
    return <span className="inline-flex items-center rounded-full border border-slate-700 px-2 py-0.5 text-xs">N/A</span>;
  }
  if (daysRemaining <= 7) {
    return <span className="inline-flex items-center rounded-full border border-red-900 bg-red-950/40 px-2 py-0.5 text-xs text-red-200">Urgent</span>;
  }
  if (daysRemaining <= 30) {
    return <span className="inline-flex items-center rounded-full border border-amber-900 bg-amber-950/40 px-2 py-0.5 text-xs text-amber-200">Soon</span>;
  }
  return <span className="inline-flex items-center rounded-full border border-emerald-900 bg-emerald-950/30 px-2 py-0.5 text-xs text-emerald-200">On Track</span>;
}

