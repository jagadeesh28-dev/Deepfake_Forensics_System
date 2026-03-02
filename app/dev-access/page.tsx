"use client";

import Link from "next/link";

/**
 * Development access page for testing admin/reviewer interfaces.
 * This page should be removed or protected in production.
 */
export default function DevAccessPage() {
  return (
    <div className="min-h-screen bg-slate-50 p-8">
      <div className="mx-auto max-w-2xl">
        <div className="mb-8 rounded-lg border border-yellow-300 bg-yellow-50 p-4">
          <h1 className="mb-2 text-xl font-semibold text-yellow-900">
            ⚠️ Development Access Only
          </h1>
          <p className="text-sm text-yellow-800">
            This page is for development/testing only. Remove or protect in
            production.
          </p>
        </div>

        <div className="space-y-4">
          <div className="rounded-lg border border-slate-200 bg-white p-6 shadow-sm">
            <h2 className="mb-4 text-lg font-semibold text-slate-900">
              Admin & Reviewer Access
            </h2>
            <div className="space-y-3">
              <Link
                href="/admin/login"
                className="block rounded border border-slate-300 bg-slate-800 px-4 py-3 text-sm font-medium text-white transition-colors hover:bg-slate-700"
              >
                Admin Login
              </Link>
              <Link
                href="/reviewer/login"
                className="block rounded border border-slate-300 bg-slate-800 px-4 py-3 text-sm font-medium text-white transition-colors hover:bg-slate-700"
              >
                Reviewer Login
              </Link>
            </div>
          </div>

          <div className="rounded-lg border border-slate-200 bg-white p-6 shadow-sm">
            <h2 className="mb-4 text-lg font-semibold text-slate-900">
              Quick Test Notes
            </h2>
            <ul className="space-y-2 text-sm text-slate-700">
              <li>
                • <strong>Mock Authentication:</strong> Any email/password works
                (frontend-only)
              </li>
              <li>
                • <strong>After Login:</strong> Both redirect to{" "}
                <code className="rounded bg-slate-100 px-1">/reviewer/dashboard</code>
              </li>
              <li>
                • <strong>Test Cases:</strong> Dashboard shows mock cases. Click
                "Review Case" to view details.
              </li>
            </ul>
          </div>

          <div className="rounded-lg border border-slate-200 bg-white p-6 shadow-sm">
            <h2 className="mb-4 text-lg font-semibold text-slate-900">
              Direct URLs
            </h2>
            <div className="space-y-2 font-mono text-xs text-slate-600">
              <div>
                <code>/admin/login</code>
              </div>
              <div>
                <code>/reviewer/login</code>
              </div>
              <div>
                <code>/reviewer/dashboard</code>
              </div>
              <div>
                <code>/reviewer/case/CASE-A1B2C3D4</code>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
