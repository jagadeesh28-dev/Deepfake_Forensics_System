import { apiFetch } from "./auth";

export interface AdminCase {
  id?: number;
  case_id: string;
  status: string;
  assigned_reviewer: string | null;
  created_at: string | null;
  priority_score?: number;
  risk_level?: string;
  content_type?: string;
}

export interface ReviewerCase {
  case_id: string;
  status: string;
  assigned_reviewer?: string | null;
  created_at?: string | null;
  priority_score?: number;
  risk_level?: string;
  content_type?: string;
}

export interface CaseDetails {
  id?: number;
  case_id: string;
  status: string;
  assigned_reviewer?: string | null;
  created_at?: string | null;
  has_media?: boolean;
  ai_result: {
    status?: string | null;
    deepfake_probability?: number | null;
    tamper_score?: number | null;
    confidence?: string | null;
    inference_mode?: string | null;
    phash_distance?: number | null;
    content_type?: string | null;
    sexual_probability?: number | null;
    risk_level?: string | null;
    priority_score?: number | null;
    reviewer_override_content_type?: string | null;
    reviewer_override_reason?: string | null;
  } | null;
  origin_intelligence?: {
    first_seen_at: string;
    reuse_count: number;
    is_near_duplicate: boolean;
    similarity_confidence: string | null;
  } | null;
  timeline?: {
    timestamp: string;
    event_type: string;
    title: string;
    description: string;
    actor: string;
    media_hash?: string | null;
  }[] | null;
}

export interface Reviewer {
  id: number;
  email: string;
  role: string;
  active: boolean;
}

// Admin APIs
export async function fetchAdminCases(token: string): Promise<AdminCase[]> {
  const res = await apiFetch("/api/admin/cases", {}, token);
  if (!res.ok) {
    throw new Error(`Failed to fetch admin cases: ${res.status}`);
  }
  return res.json();
}
export async function assignReviewer(caseId: number, reviewerId: number, token: string): Promise<void> {
  const res = await apiFetch(`/api/admin/cases/${caseId}/assign`, {
    method: "POST",
    body: JSON.stringify({ reviewer_id: reviewerId }),
  }, token);
  if (!res.ok) {
    throw new Error(`Failed to assign reviewer: ${res.status}`);
  }
}

export async function fetchReviewers(token: string): Promise<Reviewer[]> {
  const res = await apiFetch("/api/admin/reviewers", {}, token);
  if (!res.ok) {
    throw new Error(`Failed to fetch reviewers: ${res.status}`);
  }
  const data = await res.json();
  // Normalize backend shape (is_active -> active)
  return data.map((r: any) => ({
    id: r.id,
    email: r.email,
    role: r.role,
    active: Boolean(r.is_active),
  }));
}

export async function disableReviewer(reviewerId: number, token: string): Promise<void> {
  const res = await apiFetch(`/api/admin/reviewers/${reviewerId}/toggle`, {
    method: "PATCH",
  }, token);
  if (!res.ok) {
    throw new Error(`Failed to disable reviewer: ${res.status}`);
  }
}

export async function createReviewer(email: string, token: string): Promise<{ email: string, id: number, temporary_password: string }> {
  const res = await apiFetch(`/api/admin/reviewers`, {
    method: "POST",
    body: JSON.stringify({ email }),
  }, token);
  if (!res.ok) {
    const errorData = await res.json().catch(() => ({}));
    throw new Error(errorData.detail || `Failed to create reviewer: ${res.status}`);
  }
  return res.json();
}

export async function unassignCase(caseId: number, token: string): Promise<void> {
  const res = await apiFetch(`/api/admin/cases/${caseId}/assign`, {
    method: "POST",
    body: JSON.stringify({ reviewer_id: null }),
  }, token);
  if (!res.ok) {
    throw new Error(`Failed to unassign case: ${res.status}`);
  }
}

// Reviewer APIs
export async function fetchReviewerCases(token: string): Promise<ReviewerCase[]> {
  const res = await apiFetch("/api/reviewer/cases", {}, token);
  if (!res.ok) {
    throw new Error(`Failed to fetch reviewer cases: ${res.status}`);
  }
  return res.json();
}

export async function fetchCaseDetails(caseId: string, token: string): Promise<CaseDetails> {
  const res = await apiFetch(`/api/reviewer/cases/${caseId}`, {}, token);
  if (!res.ok) {
    throw new Error(`Failed to fetch case details: ${res.status}`);
  }
  return res.json();
}

export async function submitDecision(caseId: string, decision: string, token: string): Promise<void> {
  const res = await apiFetch("/api/reviewer/decision", {
    method: "POST",
    body: JSON.stringify({
      case_id: caseId,
      decision,
    }),
  }, token);
  if (!res.ok) {
    throw new Error(`Failed to submit decision: ${res.status}`);
  }
}

export async function overrideContentType(caseId: string, contentType: string, reason: string, token: string): Promise<any> {
  const res = await apiFetch(`/api/reviewer/cases/${caseId}/override-content`, {
    method: "POST",
    body: JSON.stringify({ content_type: contentType, reason }),
  }, token);
  if (!res.ok) {
    throw new Error(`Failed to override content type: ${res.status}`);
  }
  return res.json();
}