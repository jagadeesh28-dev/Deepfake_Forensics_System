"use client";

import * as React from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";

/**
 * Frame component for reviewer/admin pages.
 * Dark, professional, audit-ready layout.
 * BUG FIX #5: Add "use client" to prevent hydration mismatch and ensure client-side rendering
 */
export function ReviewerFrame({
  children,
  title = "Reviewer Dashboard",
  showLogout = false,
}: {
  children: React.ReactNode;
  title?: string;
  showLogout?: boolean;
}) {
  const router = useRouter();
  const [isLoggingOut, setIsLoggingOut] = React.useState(false);

  const handleLogout = React.useCallback(() => {
    setIsLoggingOut(true);
    // Clear auth state from localStorage
    localStorage.removeItem("token");
    localStorage.removeItem("role");
  }, []);

  React.useEffect(() => {
    if (isLoggingOut) {
      router.replace("/reviewer/login");
    }
  }, [isLoggingOut, router]);

  return (
    <div className="min-h-dvh">
      <header className="border-b border-slate-700 bg-slate-800/90 backdrop-blur-sm">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-4 py-4">
          <div className="space-y-1">
            <div className="text-sm font-semibold tracking-wide text-slate-100">
              {title}
            </div>
            <div className="text-xs text-slate-400">
              Restricted Access — Activity Logged
            </div>
          </div>
          {showLogout && (
            <button
              onClick={handleLogout}
              disabled={isLoggingOut}
              className="text-xs text-slate-400 hover:text-slate-200 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isLoggingOut ? "Logging out..." : "Logout"}
            </button>
          )}
        </div>
      </header>

      <main className="mx-auto max-w-5xl px-4 py-8">{children}</main>

      <footer className="border-t border-slate-700 bg-slate-800/90 backdrop-blur-sm mt-auto">
        <div className="mx-auto max-w-5xl px-4 py-4 text-xs text-slate-500">
          <div className="mb-3 h-px w-full bg-slate-700" />
          <div>All actions are logged and auditable.</div>
        </div>
      </footer>
    </div>
  );
}
