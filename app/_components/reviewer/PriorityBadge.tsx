import type { CasePriority } from "../../_lib/mockReviewer";

/**
 * Priority badge for reviewer cases.
 */
export function PriorityBadge({ priority }: { priority: CasePriority }) {
  const styles =
    priority === "High"
      ? "bg-red-900/50 text-red-200 border-red-700"
      : "bg-slate-700/50 text-slate-300 border-slate-600";

  return (
    <span
      className={`inline-flex items-center rounded border px-2 py-0.5 text-xs font-medium ${styles}`}
    >
      {priority}
    </span>
  );
}
