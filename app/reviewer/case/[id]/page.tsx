"use client";

import * as React from "react";
import { useParams, useRouter } from "next/navigation";
import { RestrictedSecurityShell } from "../../../_components/RestrictedSecurityShell";
import { ReviewerFrame } from "../../../_components/reviewer/ReviewerFrame";
import { useAuth } from "../../../../src/auth/AuthContext";
import {
  fetchCaseDetails,
  submitDecision,
  overrideContentType,
  type CaseDetails,
} from "../../../../src/api/admin";

// Inline log function if not in api/admin.ts yet - actually let's define it inside component or update api/admin.ts first.
// I'll stick to defining a helper inside for now to avoid switching files, or just fetch directly.
const logSecurityEvent = async (action: string, caseId: string, token: string) => {
  try {
    await fetch("http://localhost:8000/api/reviewer/log", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authorization": `Bearer ${token}`
      },
      body: JSON.stringify({ case_id: caseId, action })
    });
  } catch (e) { console.error("Log failed", e); }
};

/**
 * Reviewer case view page.
 * MOST SENSITIVE PAGE - handles actual media content.
 * Connected to backend API.
 */
export default function ReviewerCaseViewPage() {
  const params = useParams();
  const router = useRouter();
  const { token, user } = useAuth();
  const caseId = (params?.id as string) || "";

  const [caseDetails, setCaseDetails] = React.useState<CaseDetails | null>(null);
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState<string | null>(null);
  const [isViewingMedia, setIsViewingMedia] = React.useState(false);
  const [decision, setDecision] = React.useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = React.useState(false);
  const [isLocked, setIsLocked] = React.useState(false);
  const [authChecked, setAuthChecked] = React.useState(false);

  const loadCaseDetails = React.useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const details = await fetchCaseDetails(caseId, token || "");
      setCaseDetails(details);
      // Assume if we have details, it's already decided or something, but for now, not locked
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load case details");
    } finally {
      setLoading(false);
    }
  }, [caseId, token]);

  // Secure Media Fetching
  const [mediaUrl, setMediaUrl] = React.useState<string | null>(null);
  const [mediaType, setMediaType] = React.useState<string | null>(null);

  const loadMedia = async () => {
    if (!token || !caseDetails?.case_id) return;

    try {
      // Use the new secure endpoint: /api/reviewer/cases/{caseId}/media
      // Note: caseId is the string ID used in URL
      const res = await fetch(`http://localhost:8000/api/reviewer/cases/${caseId}/media`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      if (!res.ok) {
        throw new Error("Failed to load media");
      }

      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      setMediaUrl(url);
      setMediaType(blob.type);

      // Auto-reblur handled by existing timeout state
      setIsViewingMedia(true);

      // Auto-revoke URL after 5 seconds to clear memory and secure it
      setTimeout(() => {
        setIsViewingMedia(false); // UI state
        if (url) URL.revokeObjectURL(url);
        setMediaUrl(null);
      }, 5000);

    } catch (err) {
      console.error("Media fetch error:", err);
      // Optional: show error toast or state
    }
  };

  const handleViewMedia = () => {
    loadMedia();
  };

  const handleDecision = async (dec: string) => {
    if (isLocked || !token) return;

    setIsSubmitting(true);
    try {
      await submitDecision(caseId, dec, token);
      setDecision(dec);
      setIsLocked(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to submit decision");
    } finally {
      setIsSubmitting(false);
    }
  };

  const [overrideFormOpen, setOverrideFormOpen] = React.useState(false);
  const [overrideType, setOverrideType] = React.useState("NON_SEXUAL");
  const [overrideReason, setOverrideReason] = React.useState("");
  const [overrideSubmitting, setOverrideSubmitting] = React.useState(false);

  const handleOverrideSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!token || !caseDetails) return;
    setOverrideSubmitting(true);
    try {
      const res = await overrideContentType(caseId, overrideType, overrideReason, token);
      setCaseDetails({
        ...caseDetails,
        ai_result: caseDetails.ai_result ? {
          ...caseDetails.ai_result,
          content_type: overrideType,
          risk_level: res.risk_level,
          priority_score: res.priority_score,
          reviewer_override_content_type: overrideType,
          reviewer_override_reason: overrideReason
        } : null
      });
      setOverrideFormOpen(false);
      setOverrideReason("");
    } catch (err) {
      console.error(err);
      alert("Failed to save override.");
    } finally {
      setOverrideSubmitting(false);
    }
  };

  // HARD BLOCK: Auth guard - check token and role before rendering anything
  React.useEffect(() => {
    if (!token || !user) {
      setAuthChecked(false);
      router.replace("/reviewer/login");
      return;
    }

    if (user.role !== "reviewer") {
      setAuthChecked(false);
      router.replace("/reviewer/login");
      return;
    }

    setAuthChecked(true);
    loadCaseDetails();
  }, [router, token, user, loadCaseDetails]);

  // GLOBAL SECURITY LOCKDOWN
  React.useEffect(() => {
    if (loading || !token || !caseDetails?.case_id) return;

    // 1. Disable Right Click
    const handleContextMenu = (e: MouseEvent) => {
      e.preventDefault();
      logSecurityEvent("RIGHT_CLICK_ATTEMPT", caseDetails.case_id, token);
    };
    document.addEventListener("contextmenu", handleContextMenu);

    // 2. Block DevTools Shortcuts & PrintScreen (Best Effort)
    const handleKeyDown = (e: KeyboardEvent) => {
      if (
        e.key === "F12" ||
        (e.ctrlKey && e.shiftKey && ["I", "J", "C"].includes(e.key)) ||
        (e.ctrlKey && e.key === "u") ||
        (e.key === "PrintScreen")
      ) {
        e.preventDefault();
        logSecurityEvent(`BLOCKED_KEY_${e.key}`, caseDetails.case_id, token);
        alert("Security Alert: Screen capture and inspection are prohibited.");
      }
    };
    document.addEventListener("keydown", handleKeyDown);

    // 3. Blur on Window Blur / App Switch
    const handleBlur = () => {
      if (isViewingMedia) {
        setIsViewingMedia(false);
        logSecurityEvent("WINDOW_BLUR_HIDDEN", caseDetails.case_id, token);
      }
    };
    window.addEventListener("blur", handleBlur);
    document.addEventListener("visibilitychange", () => {
      if (document.hidden) handleBlur();
    });

    // 4. Detect DevTools Open (Resize)
    const handleResize = () => {
      if (window.outerWidth - window.innerWidth > 200 || window.outerHeight - window.innerHeight > 200) {
        logSecurityEvent("DEVTOOLS_DETECTED", caseDetails.case_id, token);
        // Optional: Force logout or hide content
        setIsViewingMedia(false);
        alert("Security Violation: DevTools detected.");
      }
    };
    window.addEventListener("resize", handleResize);

    return () => {
      document.removeEventListener("contextmenu", handleContextMenu);
      document.removeEventListener("keydown", handleKeyDown);
      window.removeEventListener("blur", handleBlur);
      window.removeEventListener("resize", handleResize);
    };
  }, [token, caseDetails, isViewingMedia, loading]);

  // Block render until auth is checked

  // Block render until auth is checked
  if (!authChecked) {
    return (
      <RestrictedSecurityShell watermarkText="Confidential — Internal Review">
        <ReviewerFrame title="Loading..." showLogout>
          <div className="flex items-center justify-center py-12">
            <div className="text-slate-400">Checking authorization...</div>
          </div>
        </ReviewerFrame>
      </RestrictedSecurityShell>
    );
  }


  if (loading) {
    // GLOBAL SECURITY LOCKDOWN
    // GLOBAL SECURITY LOCKDOWN: Moved to top level


    return (
      <RestrictedSecurityShell watermarkText="Confidential — Internal Review">
        <ReviewerFrame title="Loading Case..." showLogout>
          <div className="text-slate-400">Loading case details...</div>
        </ReviewerFrame>
      </RestrictedSecurityShell>
    );
  }

  if (error) {
    return (
      <RestrictedSecurityShell watermarkText="Confidential — Internal Review">
        <ReviewerFrame title="Error" showLogout>
          <div className="text-red-400">{error}</div>
        </ReviewerFrame>
      </RestrictedSecurityShell>
    );
  }

  if (!caseDetails) {
    return (
      <RestrictedSecurityShell watermarkText="Confidential — Internal Review">
        <ReviewerFrame title="Case Not Found" showLogout>
          <div className="rounded-lg border border-slate-700 bg-slate-800/50 p-8 text-center text-slate-400">
            Case not found or access denied.
          </div>
        </ReviewerFrame>
      </RestrictedSecurityShell>
    );
  }

  if (isLocked && decision) {
    return (
      <RestrictedSecurityShell watermarkText="Confidential — Internal Review">
        <ReviewerFrame title={`Case ${caseId}`} showLogout>
          <div className="space-y-6">
            <div className="rounded-lg border border-green-700 bg-green-900/20 p-6 text-center">
              <h2 className="mb-2 text-lg font-semibold text-green-200">
                Decision Recorded
              </h2>
              <p className="text-sm text-green-300">
                Your decision has been logged and submitted. This case is now
                locked.
              </p>
              <p className="mt-4 text-xs text-slate-400">
                Decision:{" "}
                <span className="font-mono">
                  {decision === "violation"
                    ? "Confirm Violation"
                    : decision === "safe"
                      ? "Mark Safe"
                      : "Request Victim Confirmation"}
                </span>
              </p>
            </div>
            <div className="flex justify-center gap-4">
              <button
                onClick={() => router.push("/reviewer/dashboard")}
                className="rounded bg-slate-700 px-4 py-2 text-sm font-medium text-slate-100 transition-colors hover:bg-slate-600"
              >
                Return to Dashboard
              </button>
            </div>
          </div>
        </ReviewerFrame>
      </RestrictedSecurityShell>
    );
  }
  return (
    <RestrictedSecurityShell watermarkText="Confidential — Internal Review">
      <ReviewerFrame title={`Case ${caseId}`} showLogout>
        <div className="space-y-6">
          {/* Header & Risk Banner */}
          <div className="flex items-center justify-between">
            <div className="flex gap-4 items-center">
              {caseDetails?.ai_result?.risk_level === "CRITICAL" && (
                <span title="CRITICAL = Sexual + Synthetic. AI assists, reviewer decides." className="inline-flex items-center gap-1.5 rounded-full bg-red-500/10 px-3 py-1 text-xs font-bold text-red-400 border border-red-500/20 shadow-[0_0_10px_rgba(239,68,68,0.2)] animate-pulse cursor-help">
                  <div className="h-1.5 w-1.5 rounded-full bg-red-400"></div>
                  CRITICAL ABUSING CONTENT
                </span>
              )}
              {caseDetails?.ai_result?.risk_level === "HIGH" && (
                <span className="inline-flex items-center gap-1.5 rounded-full bg-orange-500/10 px-3 py-1 text-xs font-bold text-orange-400 border border-orange-500/20">
                  <div className="h-1.5 w-1.5 rounded-full bg-orange-400"></div>
                  HIGH RISK
                </span>
              )}
              {caseDetails?.ai_result?.risk_level === "MEDIUM" && (
                <span className="inline-flex items-center gap-1.5 rounded-full bg-yellow-500/10 px-3 py-1 text-xs font-bold text-yellow-400 border border-yellow-500/20">
                  <div className="h-1.5 w-1.5 rounded-full bg-yellow-400"></div>
                  MEDIUM RISK
                </span>
              )}
              {caseDetails?.ai_result?.risk_level === "LOW" && (
                <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-500/10 px-3 py-1 text-xs font-bold text-emerald-400 border border-emerald-500/20">
                  <div className="h-1.5 w-1.5 rounded-full bg-emerald-400"></div>
                  LOW RISK
                </span>
              )}
            </div>
          </div>

          {/* Media Player / Viewer */}
          <div className="space-y-3 select-none">
            <h2 className="text-lg font-semibold text-slate-100 flex justify-between items-center">
              <span>Media Content</span>
              <span className="text-xs text-red-400 font-mono animate-pulse">DO NOT SHARE • TRACEABLE</span>
            </h2>

            <div className="relative group">
              {/* Dynamic Watermark Overlay */}
              {isViewingMedia && mediaUrl && (
                <div className="absolute inset-0 z-50 pointer-events-none flex items-center justify-center opacity-20"
                  style={{ backgroundImage: `url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' version='1.1' height='100px' width='100px'><text transform='translate(20, 100) rotate(-45)' fill='gray' font-size='20'>${user?.email}</text></svg>")` }}>
                  <div className="w-full h-full flex flex-wrap content-center justify-center gap-20 overflow-hidden">
                    {Array(20).fill(0).map((_, i) => (
                      <div key={i} className="transform -rotate-45 text-slate-500 font-bold text-xl whitespace-nowrap">
                        CONFIDENTIAL • {user?.email} • {new Date().toLocaleTimeString()}
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {isViewingMedia && mediaUrl ? (
                <div className="rounded-lg border border-slate-600 bg-black p-1 text-center relative overflow-hidden">

                  {mediaType?.startsWith("video/") ? (
                    <video
                      src={mediaUrl}
                      controls
                      autoPlay
                      controlsList="nodownload noremoteplayback"
                      disablePictureInPicture
                      className="max-h-96 w-full rounded"
                      onContextMenu={(e) => e.preventDefault()}
                    />
                  ) : mediaType?.startsWith("image/") ? (
                    <img
                      src={mediaUrl}
                      alt="Evidence"
                      draggable={false}
                      className="max-h-96 w-full rounded object-contain"
                      onContextMenu={(e) => e.preventDefault()}
                    />
                  ) : (
                    <div className="p-12 text-slate-400">
                      <p className="text-lg">Preview Unavailable</p>
                      <p className="text-sm mt-2">This file type cannot be previewed securely.</p>
                      <p className="text-xs text-red-500 mt-4">Download is disabled for security.</p>
                    </div>
                  )}

                  <div className="mt-2 text-xs text-slate-500">
                    (Auto-blurring in 5 seconds)
                  </div>
                </div>
              ) : (
                <div className="rounded-lg border border-slate-600 bg-slate-900/50 p-12 blur-md transition-all duration-500">
                  <div className="text-center text-slate-500">
                    <div className="mb-2 text-sm font-medium">Blurred Media</div>
                    <div className="text-xs">Content hidden. Tap "View" to inspect.</div>
                  </div>
                </div>
              )}
            </div>

            {/* Dynamic AI Analysis Panel */}
            {caseDetails?.ai_result ? (
              <div className="mt-4 rounded border border-indigo-900/50 bg-indigo-900/10 p-4">
                <h3 className="flex items-center justify-between text-xs font-bold text-indigo-400 uppercase tracking-wider mb-2">
                  <span>AI Forensics</span>
                  {(caseDetails.ai_result.status === "PENDING" || caseDetails.ai_result.status === "RUNNING") && (
                    <span className="animate-pulse text-yellow-400">Analysis In Progress...</span>
                  )}
                  {caseDetails.ai_result.status === "FAILED" && (
                    <span className="text-red-500">Analysis Failed</span>
                  )}
                  {caseDetails.ai_result.status === "COMPLETED" && (
                    <span className="text-green-400">Analysis Completed</span>
                  )}
                </h3>

                {caseDetails.ai_result.status === "COMPLETED" && (
                  <div className="space-y-3">
                    <div className="grid grid-cols-2 gap-4 text-sm">
                      <div>
                        <span className="text-slate-400">Deepfake Probability:</span>
                        <div className="text-slate-200 font-mono">
                          {((caseDetails.ai_result.deepfake_probability ?? caseDetails.ai_result.tamper_score ?? 0) * 100).toFixed(1)}%
                          <span className={
                            caseDetails.ai_result.confidence === "HIGH" ? "text-red-500 ml-2" :
                              caseDetails.ai_result.confidence === "MEDIUM" ? "text-yellow-500 ml-2" : "text-green-500 ml-2"
                          }>
                            ({caseDetails.ai_result.confidence})
                          </span>
                        </div>
                      </div>
                      <div>
                        <span className="text-slate-400">Inference Mode:</span>
                        <div className="text-emerald-400 font-mono">{caseDetails.ai_result.inference_mode === 'full' ? 'Full Inference' : 'Fallback Analysis'}</div>
                      </div>
                    </div>
                    {caseDetails.ai_result.phash_distance !== null && caseDetails.ai_result.phash_distance !== undefined && (
                      <div className="mt-2 text-xs bg-slate-800/50 p-2 rounded text-slate-300">
                        <strong>Link Analysis:</strong> This media is <span className="font-mono text-indigo-300">{caseDetails.ai_result.phash_distance}</span>-bit distance from a previously uploaded item.
                      </div>
                    )}

                    <div className="mt-4 border-t border-indigo-900/30 pt-3">
                      <h4 className="text-xs font-semibold text-slate-300 mb-2">Detailed Classifications</h4>
                      <div className="grid grid-cols-2 gap-4 text-sm mt-1">
                        <div>
                          <span className="text-slate-400">Sexual Context:</span>
                          <div className={`font-mono ${(caseDetails.ai_result.sexual_probability ?? 0) >= 0.75 ? "text-red-400" : (caseDetails.ai_result.sexual_probability ?? 0) >= 0.45 ? "text-yellow-400" : "text-emerald-400"}`}>
                            {((caseDetails.ai_result.sexual_probability ?? 0) * 100).toFixed(1)}% ({caseDetails.ai_result.content_type})
                          </div>
                        </div>
                        <div>
                          <span className="text-slate-400">Computed Priority:</span>
                          <div className="text-slate-200 font-mono text-lg">{caseDetails.ai_result.priority_score}</div>
                        </div>
                      </div>

                      {caseDetails.ai_result.reviewer_override_content_type && (
                        <div className="mt-3 text-xs bg-indigo-950/40 p-2 rounded border border-indigo-800">
                          <span className="font-bold text-indigo-300">Human Override Applied:</span> Changed to <strong>{caseDetails.ai_result.reviewer_override_content_type}</strong>. Reason: <em>{caseDetails.ai_result.reviewer_override_reason}</em>
                        </div>
                      )}

                      {!isLocked && (
                        <div className="mt-3">
                          {!overrideFormOpen ? (
                            <button type="button" onClick={() => setOverrideFormOpen(true)} className="text-xs text-indigo-400 hover:text-indigo-300 underline underline-offset-2">Override Classification</button>
                          ) : (
                            <form onSubmit={handleOverrideSubmit} className="mt-2 text-xs bg-slate-900/80 p-3 rounded space-y-2 border border-slate-700">
                              <div className="text-slate-300 font-bold mb-1">Human Intelligence Override</div>
                              <select required value={overrideType} onChange={e => setOverrideType(e.target.value)} className="w-full bg-slate-800 border-slate-700 text-slate-200 rounded px-2 py-1 focus:ring-1 focus:ring-indigo-500">
                                <option value="SEXUAL">Force SEXUAL Context (Intimate Image Abuse)</option>
                                <option value="NON_SEXUAL">Force NON_SEXUAL Context</option>
                                <option value="UNCERTAIN">Force UNCERTAIN Context</option>
                              </select>
                              <input required type="text" placeholder="Reason for overriding the AI classification (Required in court discovery)" value={overrideReason} onChange={e => setOverrideReason(e.target.value)} className="w-full bg-slate-800 border-slate-700 text-slate-200 rounded px-2 py-1 placeholder-slate-500 focus:ring-1 focus:ring-indigo-500" />
                              <div className="flex justify-end gap-2 mt-2">
                                <button type="button" onClick={() => setOverrideFormOpen(false)} className="px-2 py-1 text-slate-400 hover:text-slate-300">Cancel</button>
                                <button type="submit" disabled={overrideSubmitting} className="px-2 py-1 bg-indigo-600 hover:bg-indigo-500 text-white rounded font-medium disabled:opacity-50">Log Official Override</button>
                              </div>
                            </form>
                          )}
                        </div>
                      )}
                    </div>
                  </div>
                )}

                {(caseDetails.ai_result.status === "PENDING" || caseDetails.ai_result.status === "RUNNING") && (
                  <div className="p-4 text-center text-slate-400 text-sm">
                    Waiting for background forensic workers...
                  </div>
                )}

                <div className="mt-2 text-right">
                  <span className="text-[10px] text-slate-500">⚠ Advisory Evidence Only</span>
                </div>
              </div>
            ) : null}

            {/* Media Origin Intelligence Panel */}
            {caseDetails?.origin_intelligence ? (
              <div className={`mt-4 rounded border p-4 ${caseDetails.origin_intelligence.reuse_count > 0 || caseDetails.origin_intelligence.is_near_duplicate ? 'border-orange-900/50 bg-orange-900/10' : 'border-slate-800 bg-slate-900/50'}`}>
                <h3 className="flex items-center justify-between text-xs font-bold uppercase tracking-wider mb-3 text-orange-400">
                  <div className="flex items-center gap-2">
                    <span>🔍 Media Origin Intelligence</span>
                  </div>
                </h3>

                <div className="grid grid-cols-2 gap-4 text-sm mb-3">
                  <div>
                    <span className="text-slate-400 block mb-1">First Detected:</span>
                    <span className="text-slate-200 font-mono">
                      {new Date(caseDetails.origin_intelligence.first_seen_at).toLocaleDateString()}
                    </span>
                  </div>
                  <div>
                    <span className="text-slate-400 block mb-1">Reappearances (Exact):</span>
                    <span className="text-slate-200 font-mono">
                      {caseDetails.origin_intelligence.reuse_count} other cases
                    </span>
                  </div>
                </div>

                {caseDetails.origin_intelligence.is_near_duplicate && (
                  <div className="mb-3 text-sm">
                    <span className="text-slate-400">Similarity Confidence: </span>
                    <span className={
                      caseDetails.origin_intelligence.similarity_confidence === "HIGH" ? "font-mono text-red-400" :
                        caseDetails.origin_intelligence.similarity_confidence === "MEDIUM" ? "font-mono text-yellow-400" : "font-mono text-emerald-400"
                    }>
                      {caseDetails.origin_intelligence.similarity_confidence}
                    </span>
                  </div>
                )}

                {(caseDetails.origin_intelligence.reuse_count > 0 || caseDetails.origin_intelligence.is_near_duplicate) && (
                  <div className="mt-2 text-xs bg-orange-950/40 border border-orange-900/50 p-2 rounded text-orange-200 flex items-start gap-2">
                    <span className="mt-0.5">⚠️</span>
                    <p>This media appears in multiple cases. <strong>Possible coordinated abuse.</strong> Action recommended based on internal policy.</p>
                  </div>
                )}
              </div>
            ) : null}

            {/* Media Propagation Timeline Panel */}
            {caseDetails?.timeline && caseDetails.timeline.length > 0 ? (
              <div className="mt-4 rounded border border-slate-700 bg-slate-800/50 p-4">
                <h3 className="flex items-center justify-between text-xs font-bold uppercase tracking-wider mb-3 text-slate-300">
                  <div className="flex items-center gap-2">
                    <span>🕒 Media Propagation Timeline</span>
                  </div>
                </h3>

                <div className="space-y-4">
                  {caseDetails.timeline.map((event, idx) => (
                    <div key={idx} className="flex gap-4">
                      <div className="flex flex-col items-center">
                        <div className="w-2 h-2 rounded-full bg-indigo-500 mt-1.5" />
                        {idx !== caseDetails.timeline!.length - 1 && (
                          <div className="w-px h-full bg-slate-700 mt-2" />
                        )}
                      </div>
                      <div className="pb-4">
                        <div className="text-sm font-semibold text-slate-200">{event.title}</div>
                        <div className="text-xs text-slate-400 mt-0.5">{new Date(event.timestamp).toLocaleString()}</div>
                        <div className="text-sm text-slate-300 mt-1">{event.description}</div>
                        <div className="text-xs text-slate-500 mt-1">Actor: {event.actor === 'SYSTEM' ? 'System Orchestrator' : event.actor}</div>
                      </div>
                    </div>
                  ))}
                </div>

                <div className="mt-4 text-xs bg-slate-900/50 border border-slate-700 p-2 rounded text-slate-400 flex items-start gap-2">
                  <span className="mt-0.5">⚠️</span>
                  <p>This timeline is system-generated and audit-safe.</p>
                </div>
              </div>
            ) : null}

            <button
              onClick={handleViewMedia}
              disabled={isViewingMedia || isLocked}
              className="w-full rounded bg-slate-700 px-4 py-3 text-sm font-medium text-slate-100 transition-colors hover:bg-slate-600 focus:outline-none focus:ring-2 focus:ring-slate-500 focus:ring-offset-2 focus:ring-offset-slate-800 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isViewingMedia ? "Viewing Securely (Auto-lock in 5s)" : "Hold to View Media"}
            </button>
          </div>

          {/* Decision Buttons */}
          {!isLocked && (
            <div className="rounded-lg border border-slate-700 bg-slate-800/50 p-4">
              <h2 className="mb-4 text-lg font-semibold text-slate-100">
                Review Decision
              </h2>
              <div className="flex flex-col gap-3 sm:flex-row">
                <button
                  onClick={() => handleDecision("CONFIRMED")}
                  disabled={isSubmitting}
                  className="flex-1 rounded bg-red-900/50 px-4 py-3 text-sm font-medium text-red-200 transition-colors hover:bg-red-900/70 focus:outline-none focus:ring-2 focus:ring-red-700 focus:ring-offset-2 focus:ring-offset-slate-800 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  Confirm Violation
                </button>
                <button
                  onClick={() => handleDecision("SAFE")}
                  disabled={isSubmitting}
                  className="flex-1 rounded bg-green-900/50 px-4 py-3 text-sm font-medium text-green-200 transition-colors hover:bg-green-900/70 focus:outline-none focus:ring-2 focus:ring-green-700 focus:ring-offset-2 focus:ring-offset-slate-800 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  Mark Safe
                </button>
                <button
                  onClick={() => handleDecision("PENDING")}
                  disabled={isSubmitting}
                  className="flex-1 rounded bg-blue-900/50 px-4 py-3 text-sm font-medium text-blue-200 transition-colors hover:bg-blue-900/70 focus:outline-none focus:ring-2 focus:ring-blue-700 focus:ring-offset-2 focus:ring-offset-slate-800 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  Request Victim Confirmation
                </button>
              </div>
              {isSubmitting && (
                <p className="mt-3 text-center text-xs text-slate-400">
                  Submitting decision...
                </p>
              )}
            </div>
          )}

          {/* Security Notice */}
          <div className="rounded-lg border border-slate-700 bg-slate-800/30 p-4 flex justify-between items-center">
            <p className="text-xs text-slate-500">
              <strong className="text-slate-400">Security:</strong> No
              right-click, downloads, or inspect tools available. All actions
              are logged and auditable. Victim identity is not displayed.
            </p>
            <div className="text-[10px] text-slate-600 font-mono ml-4 shrink-0" title="System Capability Version for Audits">
              system_capability_version = "v1.0"
            </div>
          </div>
        </div>
      </ReviewerFrame>
    </RestrictedSecurityShell>
  );
}
