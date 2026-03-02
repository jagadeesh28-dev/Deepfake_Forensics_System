"use client";

import * as React from "react";

/**
 * Global "security UI" rules.
 * Frontend-only deterrents (not a security boundary):
 * - Disable right-click
 * - Disable text selection
 * - Blur on tab/app switch
 * - Watermark overlay
 */
export function SafetyShell({ children }: { children: React.ReactNode }) {
  const [blurred, setBlurred] = React.useState(false);

  React.useEffect(() => {
    const onVisibilityChange = () => setBlurred(document.hidden);

    // Blur when the tab is not active
    document.addEventListener("visibilitychange", onVisibilityChange);
    onVisibilityChange();

    // Disable right-click + selection (simple deterrent)
    const prevent = (e: Event) => e.preventDefault();
    document.addEventListener("contextmenu", prevent);
    document.addEventListener("selectstart", prevent);

    return () => {
      document.removeEventListener("visibilitychange", onVisibilityChange);
      document.removeEventListener("contextmenu", prevent);
      document.removeEventListener("selectstart", prevent);
    };
  }, []);

  return (
    <div className="relative min-h-dvh bg-gradient-to-b from-slate-100 via-white to-white text-slate-900">
      <div className={blurred ? "blur-md" : ""}>{children}</div>

      {/* Watermark overlay (no links, no interactions) */}
      <div
        aria-hidden="true"
        className="pointer-events-none fixed inset-0 flex items-center justify-center"
      >
        <div className="select-none text-slate-300/50 text-xs sm:text-sm rotate-[-20deg] tracking-[0.35em] uppercase">
          Confidential — Case Review
        </div>
      </div>
    </div>
  );
}

