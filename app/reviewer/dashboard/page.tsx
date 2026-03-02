"use client";

import * as React from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { RestrictedSecurityShell } from "../../_components/RestrictedSecurityShell";
import { ReviewerFrame } from "../../_components/reviewer/ReviewerFrame";
import { fetchReviewerCases, type ReviewerCase } from "../../../src/api/admin";
import { useAuth } from "../../../src/auth/AuthContext";

/**
 * Reviewer dashboard.
 * Lists assigned cases only.
 * Connected to backend API.
 */
export default function ReviewerDashboardPage() {
  const router = useRouter();
  const { token, user } = useAuth();
  const [cases, setCases] = React.useState<ReviewerCase[]>([]);
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState<string | null>(null);

  const loadCases = React.useCallback(async () => {
    if (!token) return;
    try {
      setLoading(true);
      setError(null);
      const data = await fetchReviewerCases(token);
      setCases(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load cases");
    } finally {
      setLoading(false);
    }
  }, [token]);

  React.useEffect(() => {
    if (!token || user?.role !== "reviewer") {
      router.replace("/reviewer/login");
      return;
    }
    loadCases();
  }, [router, token, user, loadCases]);

  // HARD BLOCK: Never render before auth is ready
  if (!token || !user) {
    return (
      <RestrictedSecurityShell watermarkText="Confidential — Authorized Review Only">
        <div className="flex items-center justify-center min-h-screen">
          <div className="text-slate-400">Checking authorization...</div>
        </div>
      </RestrictedSecurityShell>
    );
  }

  if (user.role !== "reviewer") {
    return null; // Redirect in progress
  }

  // HARD BLOCK: Validate data before rendering
  if (loading) {
    return (
      <RestrictedSecurityShell watermarkText="Confidential — Authorized Review Only">
        <ReviewerFrame title="Reviewer Dashboard" showLogout>
          <div className="flex items-center justify-center py-12">
            <div className="text-slate-400">Loading cases...</div>
          </div>
        </ReviewerFrame>
      </RestrictedSecurityShell>
    );
  }

  if (error) {
    return (
      <RestrictedSecurityShell watermarkText="Confidential — Authorized Review Only">
        <ReviewerFrame title="Reviewer Dashboard" showLogout>
          <div className="rounded-lg border border-red-700 bg-red-900/20 p-4">
            <p className="text-sm font-semibold text-red-200">Error loading cases</p>
            <p className="mt-1 text-xs text-red-300/80">{error}</p>
          </div>
        </ReviewerFrame>
      </RestrictedSecurityShell>
    );
  }

  // CRITICAL: Validate cases is safe array before any .map()
  if (!Array.isArray(cases)) {
    return (
      <RestrictedSecurityShell watermarkText="Confidential — Authorized Review Only">
        <ReviewerFrame title="Reviewer Dashboard" showLogout>
          <div className="rounded-lg border border-red-700 bg-red-900/20 p-4">
            <p className="text-sm font-semibold text-red-200">Invalid data received</p>
            <p className="mt-1 text-xs text-red-300/80">Cases data is not available</p>
          </div>
        </ReviewerFrame>
      </RestrictedSecurityShell>
    );
  }

  const getStatusColor = (status: string): string => {
    switch (status.toLowerCase()) {
      case "pending":
        return "bg-slate-700/50 text-slate-300 border-slate-600";
      case "under_review":
        return "bg-blue-900/50 text-blue-200 border-blue-700";
      case "completed":
        return "bg-green-900/50 text-green-200 border-green-700";
      default:
        return "bg-slate-700/50 text-slate-300 border-slate-600";
    }
  };

  return (
    <RestrictedSecurityShell watermarkText="Confidential — Authorized Review Only">
      <ReviewerFrame title="Reviewer Dashboard" showLogout>
        <div className="mb-6">
          <h1 className="mb-2 text-2xl font-semibold text-slate-100">
            Assigned Cases
          </h1>
          <p className="text-sm text-slate-400">
            Review and process your assigned cases. No media previews on this
            page.
          </p>
        </div>

        <div className="space-y-3">
          {!loading && !error && cases.length === 0 && (
            <div className="rounded-lg border border-slate-700 bg-slate-800/50 p-8 text-center text-slate-400">
              No cases assigned yet.
            </div>
          )}
          {!loading && !error && cases.map((caseItem, index) => (
            <div
              key={`${caseItem.case_id ?? "case"}-${index}`}
              className="rounded-lg border border-slate-700 bg-slate-800/50 p-4 backdrop-blur-sm"
            >
              <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                <div className="flex-1 space-y-2">
                  <div className="flex items-center gap-3">
                    <div className="font-mono text-sm font-medium text-slate-100">
                      {caseItem.case_id}
                    </div>
                    <span
                      className={`inline-flex items-center rounded border px-2 py-0.5 text-xs font-medium ${getStatusColor(
                        caseItem.status
                      )}`}
                    >
                      {caseItem.status.replace("_", " ")}
                    </span>
                    <div className="ml-4 text-xs text-slate-400">
                      {caseItem.created_at ? new Date(caseItem.created_at).toLocaleString() : "—"}
                    </div>
                  </div>
                </div>
                <div className="flex-shrink-0">
                  <Link
                    href={`/reviewer/case/${caseItem.case_id}`}
                    className="inline-block rounded bg-slate-700 px-4 py-2 text-sm font-medium text-slate-100 transition-colors hover:bg-slate-600 focus:outline-none focus:ring-2 focus:ring-slate-500 focus:ring-offset-2 focus:ring-offset-slate-800"
                  >
                    Review Case
                  </Link>
                </div>
              </div>
            </div>
          ))}
        </div>

        <div className="mt-8 rounded-lg border border-slate-700 bg-slate-800/30 p-4">
          <p className="text-xs text-slate-500">
            <strong className="text-slate-400">Security Notice:</strong> No
            media previews, downloads, or exports available on this page. All
            actions are logged and auditable. Victim identity is not displayed.
          </p>
        </div>
      </ReviewerFrame>
    </RestrictedSecurityShell>
  );
}
