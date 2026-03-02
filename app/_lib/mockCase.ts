import type { CaseStatus } from "../_components/StatusBadge";

/**
 * Frontend-only mock status.
 * Later this will come from the backend (e.g. GET /case/:id).
 */
export function getMockStatus(): CaseStatus {
  // For now, all cases are under review
  return "Under Review";
}

/**
 * Frontend-only mock Case ID.
 * Later this will be created server-side when the upload is submitted.
 */
export function createMockCaseId() {
  const rand = Math.random().toString(36).slice(2, 10).toUpperCase();
  return `CASE-${rand}`;
}

