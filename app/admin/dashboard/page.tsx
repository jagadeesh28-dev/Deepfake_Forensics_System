"use client";

import * as React from "react";
import { useRouter } from "next/navigation";
import { RestrictedSecurityShell } from "../../_components/RestrictedSecurityShell";
import { ReviewerFrame } from "../../_components/reviewer/ReviewerFrame";
import {
  fetchAdminCases,
  assignReviewer,
  fetchReviewers,
  disableReviewer,
  unassignCase,
  createReviewer,
  type AdminCase,
  type Reviewer,
} from "../../../src/api/admin";

export default function AdminDashboardPage() {
  const router = useRouter();
  const [cases, setCases] = React.useState<AdminCase[]>([]);
  const [reviewers, setReviewers] = React.useState<Reviewer[]>([]);
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState<string | null>(null);
  const [selectedCase, setSelectedCase] = React.useState<number | null>(null);
  const [showReviewers, setShowReviewers] = React.useState(false);
  const [assigning, setAssigning] = React.useState(false);
  const [token, setToken] = React.useState<string | null>(null);
  const [authChecked, setAuthChecked] = React.useState(false);
  const [isAuthorized, setIsAuthorized] = React.useState(false);
  const [newReviewerEmail, setNewReviewerEmail] = React.useState("");
  const [creatingReviewer, setCreatingReviewer] = React.useState(false);
  const [createdPassword, setCreatedPassword] = React.useState<string | null>(null);
  const [showCreateForm, setShowCreateForm] = React.useState(false);
  const [createError, setCreateError] = React.useState<string | null>(null);

  // BUG FIX #1 & #2: Defer token/role reads to useEffect to prevent hydration mismatch
  // BUG FIX #3: Add auth guard state to prevent rendering before validation
  React.useEffect(() => {
    const storedToken = localStorage.getItem("token");
    const role = localStorage.getItem("role");

    if (!storedToken || role !== "admin") {
      setAuthChecked(true);
      setIsAuthorized(false);
      router.replace("/admin/login");
      return;
    }

    setToken(storedToken);
    setIsAuthorized(true);
    setAuthChecked(true);
  }, [router]);

  // BUG FIX #4: Stabilize fetchCases - depend only on token state, not function
  React.useEffect(() => {
    if (!token || !authChecked || !isAuthorized) return;

    const loadAll = async () => {
      setLoading(true);
      try {
        const [dataCases, dataReviewers] = await Promise.all([
          fetchAdminCases(token),
          fetchReviewers(token),
        ]);
        setCases(dataCases);
        setReviewers(dataReviewers);
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load data");
      } finally {
        setLoading(false);
      }
    };

    loadAll();
  }, [token, authChecked, isAuthorized]);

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

  const handleAssignReviewer = async (caseId: number | null, reviewerId: number) => {
    if (!token || caseId == null) return;
    setAssigning(true);
    try {
      await assignReviewer(caseId, reviewerId, token);
      // Reload cases after assignment
      const data = await fetchAdminCases(token);
      setCases(data);
      setSelectedCase(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to assign reviewer");
    } finally {
      setAssigning(false);
    }
  };

  const handleDisableReviewer = (reviewerId: number) => {
    if (!token) return;
    (async () => {
      try {
        await disableReviewer(reviewerId, token);
        const updated = await fetchReviewers(token);
        setReviewers(updated);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to disable reviewer");
      }
    })();
  };

  const handleCreateReviewer = async () => {
    if (!token || !newReviewerEmail.trim()) return;
    setCreatingReviewer(true);
    setCreateError(null);
    setCreatedPassword(null);

    try {
      const result = await createReviewer(newReviewerEmail, token);
      setCreatedPassword(result.temporary_password);
      setNewReviewerEmail("");
      // Reload reviewers list
      const updated = await fetchReviewers(token);
      setReviewers(updated);
    } catch (err) {
      setCreateError(err instanceof Error ? err.message : "Failed to create reviewer");
    } finally {
      setCreatingReviewer(false);
    }
  };

  // Block render until auth is checked and user is authorized
  if (!authChecked) {
    return (
      <RestrictedSecurityShell watermarkText="Admin Access – Confidential">
        <div className="flex items-center justify-center min-h-screen">
          <div className="text-slate-400">Checking authorization...</div>
        </div>
      </RestrictedSecurityShell>
    );
  }

  if (!isAuthorized) {
    return null; // Redirect in progress, don't render
  }

  // HARD BLOCK: Validate data before rendering
  if (loading) {
    return (
      <RestrictedSecurityShell watermarkText="Admin Access – Confidential">
        <ReviewerFrame title="Admin Dashboard" showLogout>
          <div className="flex items-center justify-center py-12">
            <div className="text-slate-400">Loading cases...</div>
          </div>
        </ReviewerFrame>
      </RestrictedSecurityShell>
    );
  }

  if (error) {
    return (
      <RestrictedSecurityShell watermarkText="Admin Access – Confidential">
        <ReviewerFrame title="Admin Dashboard" showLogout>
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
      <RestrictedSecurityShell watermarkText="Admin Access – Confidential">
        <ReviewerFrame title="Admin Dashboard" showLogout>
          <div className="rounded-lg border border-red-700 bg-red-900/20 p-4">
            <p className="text-sm font-semibold text-red-200">Invalid data received</p>
            <p className="mt-1 text-xs text-red-300/80">Cases data is not available</p>
          </div>
        </ReviewerFrame>
      </RestrictedSecurityShell>
    );
  }

  return (
    <RestrictedSecurityShell watermarkText="Admin Access – Confidential">
      <ReviewerFrame title="Admin Dashboard" showLogout>
        {/* Warning Banner */}
        <div className="mb-6 rounded-lg border border-red-700 bg-red-900/20 p-4">
          <p className="text-sm font-semibold text-red-200">
            ⚠️ Restricted system – authorized personnel only
          </p>
          <p className="mt-1 text-xs text-red-300/80">
            All actions are logged and monitored. No media access available.
          </p>
        </div>

        {/* Create Reviewer Section */}
        <div className="mb-6 rounded-lg border border-slate-700 bg-slate-800/50 p-4">
          <div className="mb-3 flex items-center justify-between">
            <h2 className="text-lg font-semibold text-slate-100">Create Reviewer</h2>
            <button
              onClick={() => setShowCreateForm(!showCreateForm)}
              className="rounded bg-slate-700 px-3 py-1 text-xs font-medium text-slate-100 transition-colors hover:bg-slate-600"
            >
              {showCreateForm ? "Hide" : "Show"}
            </button>
          </div>
          {showCreateForm && (
            <div className="space-y-3">
              <input
                type="email"
                placeholder="reviewer@example.com"
                value={newReviewerEmail}
                onChange={(e) => setNewReviewerEmail(e.target.value)}
                disabled={creatingReviewer}
                className="w-full rounded border border-slate-600 bg-slate-900/50 px-3 py-2 text-sm text-slate-100 placeholder-slate-500 focus:border-slate-400 focus:outline-none disabled:opacity-50"
              />
              <button
                onClick={handleCreateReviewer}
                disabled={creatingReviewer || !newReviewerEmail.trim()}
                className="w-full rounded bg-green-900/50 px-3 py-2 text-sm font-medium text-green-200 transition-colors hover:bg-green-900/70 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {creatingReviewer ? "Creating..." : "Create Reviewer"}
              </button>
              {createError && (
                <div className="rounded border border-red-700 bg-red-900/20 p-3">
                  <p className="text-xs font-semibold text-red-200">❌ Error</p>
                  <p className="mt-1 text-xs text-red-300">{createError}</p>
                </div>
              )}
              {createdPassword && (
                <div className="rounded border border-green-700 bg-green-900/20 p-3">
                  <p className="text-xs font-semibold text-green-200">✅ Reviewer Created!</p>
                  <p className="mt-1 text-xs text-green-300">Email: <span className="font-mono">{newReviewerEmail}</span></p>
                  <p className="mt-1 text-xs text-green-300">Temporary Password: <span className="font-mono font-semibold select-all">{createdPassword}</span></p>
                  <p className="mt-2 text-xs text-green-300/70">Share these credentials with the reviewer. They will be required to reset the password on first login.</p>
                  <button
                    onClick={() => setCreatedPassword(null)}
                    className="mt-2 rounded bg-green-700/50 px-2 py-1 text-xs text-green-200 hover:bg-green-700/70"
                  >
                    OK
                  </button>
                </div>
              )}
            </div>
          )}
        </div>

        {/* Stats Summary */}
        <div className="mb-6 grid grid-cols-1 gap-4 sm:grid-cols-3">
          <div className="rounded-lg border border-slate-700 bg-slate-800/50 p-4">
            <div className="text-2xl font-semibold text-slate-100">
              {cases.length}
            </div>
            <div className="text-xs text-slate-400">Total Cases</div>
          </div>
          <div className="rounded-lg border border-slate-700 bg-slate-800/50 p-4">
            <div className="text-2xl font-semibold text-blue-200">
              {cases.filter((c) => c.status === "UNDER_REVIEW").length}
            </div>
            <div className="text-xs text-slate-400">In Review</div>
          </div>
          <div className="rounded-lg border border-slate-700 bg-slate-800/50 p-4">
            <div className="text-2xl font-semibold text-green-200">
              {cases.filter((c) => c.status === "COMPLETED").length}
            </div>
            <div className="text-xs text-slate-400">Completed</div>
          </div>
        </div>

        {/* Cases Table */}
        <div className="mb-6">
          <h2 className="mb-4 text-lg font-semibold text-slate-100">All Cases</h2>
          {loading && <div className="text-slate-400">Loading cases...</div>}
          {error && <div className="text-red-400">{error}</div>}
          {!loading && !error && cases.length === 0 && (
            <div className="rounded-lg border border-slate-700 bg-slate-800/50 p-8 text-center text-slate-400">
              No cases found.
            </div>
          )}
          {!loading && !error && cases.length > 0 && (
            <div className="overflow-x-auto rounded-lg border border-slate-700 bg-slate-800/50">
              <table className="w-full text-sm">
                <thead className="border-b border-slate-700 bg-slate-800/70">
                  <tr>
                    <th className="px-4 py-3 text-left text-xs font-semibold uppercase text-slate-300">
                      Case ID
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-semibold uppercase text-slate-300">
                      Status
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-semibold uppercase text-slate-300">
                      Assigned
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-semibold uppercase text-slate-300">
                      Timestamp
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-semibold uppercase text-slate-300">
                      Actions
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {cases.map((caseItem, index) => (
                    <tr
                      key={`${caseItem.case_id ?? "case"}-${index}`}
                      className="border-b border-slate-700 hover:bg-slate-800/30"
                    >
                      <td className="px-4 py-3 text-slate-100">
                        {caseItem.case_id}
                      </td>
                      <td className="px-4 py-3">
                        <span
                          className={`inline-flex items-center rounded px-2 py-0.5 text-xs ${getStatusColor(
                            caseItem.status
                          )}`}
                        >
                          {caseItem.status.replace("_", " ").toUpperCase()}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-slate-300">
                        {caseItem.assigned_reviewer || "Unassigned"}
                      </td>
                      <td className="px-4 py-3 text-slate-400">
                        {caseItem.created_at ? new Date(caseItem.created_at).toLocaleString() : "—"}
                      </td>
                      <td className="px-4 py-3">
                        <button
                          onClick={() =>
                            setSelectedCase(
                              selectedCase === caseItem.id
                                ? null
                                : caseItem.id ?? null
                            )
                          }
                          className="rounded bg-slate-700 px-3 py-1 text-xs font-medium text-slate-100 transition-colors hover:bg-slate-600"
                        >
                          {selectedCase === caseItem.id ? "Cancel" : "Assign"}
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {/* Assignment Modal */}
          {selectedCase && (
            <div className="mt-4 rounded-lg border border-slate-700 bg-slate-800/70 p-4">
              <h3 className="mb-3 text-sm font-semibold text-slate-100">
                Assign Reviewer: {selectedCase}
              </h3>
              <div className="space-y-2">
                {reviewers
                  .filter((r) => r.active)
                  .map((reviewer, index) => (
                    <button
                      key={`${reviewer.id ?? "reviewer"}-${index}`}
                      onClick={() => handleAssignReviewer(selectedCase, reviewer.id)}
                      disabled={assigning}
                      className="block w-full rounded border border-slate-600 bg-slate-900/50 px-3 py-2 text-left text-xs text-slate-300 transition-colors hover:bg-slate-700 disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                      {assigning ? "Assigning..." : `${reviewer.email}`}
                    </button>
                  ))}
                <button
                  onClick={async () => {
                    if (!token || !selectedCase) return;
                    setAssigning(true);
                    try {
                      await unassignCase(selectedCase, token);
                      const data = await fetchAdminCases(token);
                      setCases(data);
                      setSelectedCase(null);
                    } catch (err) {
                      setError(err instanceof Error ? err.message : "Failed to unassign");
                    } finally {
                      setAssigning(false);
                    }
                  }}
                  disabled={assigning}
                  className="block w-full rounded border border-slate-600 bg-slate-900/50 px-3 py-2 text-left text-xs text-slate-400 transition-colors hover:bg-slate-700 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {assigning ? "Unassigning..." : "Unassign"}
                </button>
              </div>
            </div>
          )}
        </div>

        {/* Reviewer Management */}
        <div className="mb-6">
          <div className="mb-3 flex items-center justify-between">
            <h2 className="text-lg font-semibold text-slate-100">
              Reviewer Management
            </h2>
            <button
              onClick={() => setShowReviewers(!showReviewers)}
              className="rounded bg-slate-700 px-3 py-1 text-xs font-medium text-slate-100 transition-colors hover:bg-slate-600"
            >
              {showReviewers ? "Hide" : "Show"}
            </button>
          </div>
          {showReviewers && (
            <div className="space-y-2 rounded-lg border border-slate-700 bg-slate-800/50 p-4">
              {reviewers.map((reviewer, index) => (
                <div
                  key={`${reviewer.id ?? "reviewer"}-${index}`}
                  className="flex items-center justify-between rounded border border-slate-700 bg-slate-900/50 p-3"
                >
                  <div>
                    <div className="text-sm font-medium text-slate-100">
                      {reviewer.email}
                    </div>
                    <div className="text-xs text-slate-400">{reviewer.role}</div>
                    <div className="mt-1">
                      <span
                        className={`inline-flex items-center rounded px-2 py-0.5 text-xs ${reviewer.active
                            ? "bg-green-900/50 text-green-200"
                            : "bg-red-900/50 text-red-200"
                          }`}
                      >
                        {reviewer.active ? "Active" : "Disabled"}
                      </span>
                    </div>
                  </div>
                  {reviewer.active && (
                    <button
                      onClick={() => handleDisableReviewer(reviewer.id)}
                      className="rounded bg-red-900/50 px-3 py-1 text-xs font-medium text-red-200 transition-colors hover:bg-red-900/70"
                    >
                      Disable
                    </button>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Security Notice */}
        <div className="rounded-lg border border-slate-700 bg-slate-800/30 p-4">
          <p className="text-xs text-slate-500">
            <strong className="text-slate-400">Security Notice:</strong> Admin
            access provides system management only. No media viewing, downloads,
            or file access. All actions are logged and auditable.
          </p>
        </div>
      </ReviewerFrame>
    </RestrictedSecurityShell>
  );
}
