/**
 * Mock data for reviewer/admin interfaces.
 * Frontend-only. Later this will come from backend APIs.
 */

export type CasePriority = "Normal" | "High";

export type ReviewerCaseStatus = "Pending" | "In Review" | "Completed";

export interface Reviewer {
  id: string;
  name: string;
  email: string;
  active: boolean;
}

export interface ReviewerCase {
  id: string;
  status: ReviewerCaseStatus;
  priority: CasePriority;
  submittedAt: string; // ISO date string
  assignedReviewerId: string | null; // null = unassigned
}

export interface AuditLogEntry {
  id: string;
  timestamp: string;
  action: string;
  actor: string;
  caseId?: string;
  details: string;
}

/**
 * Mock reviewers list.
 * In production, this would come from: GET /admin/reviewers
 */
export function getMockReviewers(): Reviewer[] {
  return [
    {
      id: "REV-001",
      name: "Dr. Sarah Chen",
      email: "s.chen@forensics.example.com",
      active: true,
    },
    {
      id: "REV-002",
      name: "James Mitchell",
      email: "j.mitchell@forensics.example.com",
      active: true,
    },
    {
      id: "REV-003",
      name: "Dr. Maria Rodriguez",
      email: "m.rodriguez@forensics.example.com",
      active: false,
    },
  ];
}

/**
 * Mock cases for admin dashboard (all cases).
 * In production, this would come from: GET /admin/cases
 */
export function getMockAdminCases(): ReviewerCase[] {
  return [
    {
      id: "CASE-A1B2C3D4",
      status: "In Review",
      priority: "High",
      submittedAt: "2024-01-15T10:30:00Z",
      assignedReviewerId: "REV-001",
    },
    {
      id: "CASE-E5F6G7H8",
      status: "Pending",
      priority: "Normal",
      submittedAt: "2024-01-16T14:20:00Z",
      assignedReviewerId: null,
    },
    {
      id: "CASE-I9J0K1L2",
      status: "In Review",
      priority: "High",
      submittedAt: "2024-01-17T09:15:00Z",
      assignedReviewerId: "REV-002",
    },
    {
      id: "CASE-M3N4O5P6",
      status: "Completed",
      priority: "Normal",
      submittedAt: "2024-01-14T16:45:00Z",
      assignedReviewerId: "REV-001",
    },
    {
      id: "CASE-Q7R8S9T0",
      status: "Pending",
      priority: "High",
      submittedAt: "2024-01-18T11:00:00Z",
      assignedReviewerId: null,
    },
  ];
}

/**
 * Mock cases for reviewer dashboard (assigned cases only).
 * In production, this would come from: GET /reviewer/cases
 */
export function getMockReviewerCases(reviewerId: string): ReviewerCase[] {
  const allCases = getMockAdminCases();
  return allCases.filter((c) => c.assignedReviewerId === reviewerId);
}

/**
 * Mock audit logs.
 * In production, this would come from: GET /admin/audit-logs
 */
export function getMockAuditLogs(): AuditLogEntry[] {
  return [
    {
      id: "LOG-001",
      timestamp: "2024-01-18T14:30:00Z",
      action: "Case Assigned",
      actor: "admin@system.example.com",
      caseId: "CASE-A1B2C3D4",
      details: "Assigned to Dr. Sarah Chen (REV-001)",
    },
    {
      id: "LOG-002",
      timestamp: "2024-01-18T13:15:00Z",
      action: "Review Decision",
      actor: "s.chen@forensics.example.com",
      caseId: "CASE-M3N4O5P6",
      details: "Decision: Mark Safe",
    },
    {
      id: "LOG-003",
      timestamp: "2024-01-18T12:00:00Z",
      action: "Reviewer Disabled",
      actor: "admin@system.example.com",
      details: "Disabled reviewer: Dr. Maria Rodriguez (REV-003)",
    },
    {
      id: "LOG-004",
      timestamp: "2024-01-18T10:45:00Z",
      action: "Case Reassigned",
      actor: "admin@system.example.com",
      caseId: "CASE-I9J0K1L2",
      details: "Reassigned from REV-001 to REV-002",
    },
    {
      id: "LOG-005",
      timestamp: "2024-01-18T09:30:00Z",
      action: "Case Submitted",
      actor: "system",
      caseId: "CASE-Q7R8S9T0",
      details: "New case submitted by victim",
    },
  ];
}

/**
 * Mock case details for reviewer case view.
 * In production, this would come from: GET /reviewer/case/:id
 */
export interface ReviewerCaseDetails extends ReviewerCase {
  aiSummary: string;
  flags: {
    possibleDeepfake: boolean;
    explicitContent: boolean;
    nonConsensual: boolean;
  };
  decision?: "violation" | "safe" | "pending_confirmation";
}

export function getMockCaseDetails(caseId: string): ReviewerCaseDetails | null {
  // Mock deterministic data based on case ID
  const cases: Record<string, ReviewerCaseDetails> = {
    "CASE-A1B2C3D4": {
      id: "CASE-A1B2C3D4",
      status: "In Review",
      priority: "High",
      submittedAt: "2024-01-15T10:30:00Z",
      assignedReviewerId: "REV-001",
      aiSummary:
        "Analysis indicates potential deepfake characteristics. Facial inconsistencies detected in 3 frames. Audio-visual sync anomalies present. Requires manual review.",
      flags: {
        possibleDeepfake: true,
        explicitContent: false,
        nonConsensual: true,
      },
    },
    "CASE-E5F6G7H8": {
      id: "CASE-E5F6G7H8",
      status: "Pending",
      priority: "Normal",
      submittedAt: "2024-01-16T14:20:00Z",
      assignedReviewerId: null,
      aiSummary:
        "Content appears authentic. No deepfake indicators detected. Standard review recommended.",
      flags: {
        possibleDeepfake: false,
        explicitContent: false,
        nonConsensual: false,
      },
    },
    "CASE-I9J0K1L2": {
      id: "CASE-I9J0K1L2",
      status: "In Review",
      priority: "High",
      submittedAt: "2024-01-17T09:15:00Z",
      assignedReviewerId: "REV-002",
      aiSummary:
        "High confidence deepfake detection. Multiple manipulation artifacts identified. Explicit content flagged. Immediate review required.",
      flags: {
        possibleDeepfake: true,
        explicitContent: true,
        nonConsensual: true,
      },
    },
    "CASE-M3N4O5P6": {
      id: "CASE-M3N4O5P6",
      status: "Completed",
      priority: "Normal",
      submittedAt: "2024-01-14T16:45:00Z",
      assignedReviewerId: "REV-001",
      aiSummary:
        "Review completed. Content verified as authentic. No violations detected.",
      flags: {
        possibleDeepfake: false,
        explicitContent: false,
        nonConsensual: false,
      },
      decision: "safe",
    },
    "CASE-Q7R8S9T0": {
      id: "CASE-Q7R8S9T0",
      status: "Pending",
      priority: "High",
      submittedAt: "2024-01-18T11:00:00Z",
      assignedReviewerId: null,
      aiSummary:
        "Pending initial analysis. High priority case awaiting assignment.",
      flags: {
        possibleDeepfake: false,
        explicitContent: false,
        nonConsensual: false,
      },
    },
  };

  return cases[caseId] || null;
}
