"use client";

import * as React from "react";

/**
 * Stricter security UI shell for reviewer/admin pages.
 * Frontend-only deterrents (not a security boundary):
 * - Disable right-click
 * - Disable text selection
 * - Disable drag
 * - Blur on tab/app switch
 * - Watermark overlay (dark theme)
 * - Screenshot warning (UI only)
 */
export function RestrictedSecurityShell({
  children,
  watermarkText = "Confidential — Internal Review",
}: {
  children: React.ReactNode;
  watermarkText?: string;
}) {
  const [blurred, setBlurred] = React.useState(false);

  React.useEffect(() => {
    const onVisibilityChange = () => setBlurred(document.hidden);

    // Blur when the tab is not active
    document.addEventListener("visibilitychange", onVisibilityChange);
    onVisibilityChange();

    // Disable right-click, selection, drag (simple deterrents)
    const prevent = (e: Event) => e.preventDefault();
    document.addEventListener("contextmenu", prevent);
    document.addEventListener("selectstart", prevent);
    document.addEventListener("dragstart", prevent);
    document.addEventListener("drag", prevent);

    // Disable common screenshot shortcuts and copy shortcuts (UI warning only)
    const handleKeyDown = (e: KeyboardEvent) => {
      // Windows: PrintScreen
      // Mac: Cmd+Shift+3/4/5
      if (
        e.key === "PrintScreen" ||
        (e.metaKey && e.shiftKey && ["3", "4", "5"].includes(e.key))
      ) {
        // UI warning only - cannot actually prevent screenshots
        console.warn("Screenshot attempt detected. Activity is logged.");
      }
      // Disable copy shortcuts (Ctrl+C, Cmd+C)
      if ((e.ctrlKey || e.metaKey) && e.key === "c") {
        e.preventDefault();
        console.warn("Copy disabled. Activity is logged.");
      }
    };
    document.addEventListener("keydown", handleKeyDown);

    return () => {
      document.removeEventListener("visibilitychange", onVisibilityChange);
      document.removeEventListener("contextmenu", prevent);
      document.removeEventListener("selectstart", prevent);
      document.removeEventListener("dragstart", prevent);
      document.removeEventListener("drag", prevent);
      document.removeEventListener("keydown", handleKeyDown);
    };
  }, []);

  return (
    <div className="relative min-h-dvh bg-slate-900 text-slate-100">
      <div className={blurred ? "blur-md" : ""}>{children}</div>

      {/* Watermark overlay (dark theme, no interactions) */}
      <div
        aria-hidden="true"
        className="pointer-events-none fixed inset-0 flex items-center justify-center"
      >
        <div className="select-none text-slate-700/40 text-sm sm:text-base rotate-[-20deg] tracking-[0.4em] uppercase font-mono">
          {watermarkText}
        </div>
      </div>
    </div>
  );
}
