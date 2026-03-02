import * as React from "react";

export type CaseStatus = "Submitted" | "Under Review" | "Review Completed";

const styles: Record<CaseStatus, string> = {
  Submitted: "bg-slate-100 text-slate-800 ring-slate-300",
  "Under Review": "bg-blue-50 text-blue-800 ring-blue-200",
  "Review Completed": "bg-emerald-50 text-emerald-800 ring-emerald-200",
};

export function StatusBadge({ status }: { status: CaseStatus }) {
  return (
    <span
      className={[
        "inline-flex items-center rounded-full px-2.5 py-1 text-xs font-semibold ring-1",
        styles[status],
      ].join(" ")}
    >
      {status}
    </span>
  );
}

