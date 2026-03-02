"use client";

import * as React from "react";
import { useRouter } from "next/navigation";
import { RestrictedSecurityShell } from "../../_components/RestrictedSecurityShell";

export default function ReviewerActivatePage() {
  const router = useRouter();
  const [token, setToken] = React.useState<string | null>(null);

  React.useEffect(() => {
    try {
      const params = new URLSearchParams(window.location.search);
      setToken(params.get("token"));
    } catch (e) {
      setToken(null);
    }
  }, []);
  const [password, setPassword] = React.useState("");
  const [confirmPassword, setConfirmPassword] = React.useState("");
  const [isSubmitting, setIsSubmitting] = React.useState(false);
  const [error, setError] = React.useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    if (password !== confirmPassword) {
      setError("Passwords do not match");
      return;
    }

    if (!token) {
      setError("Invalid activation link");
      return;
    }

    setIsSubmitting(true);

    try {
      const res = await fetch("http://localhost:8000/api/auth/activate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ token, password }),
      });

      if (!res.ok) {
        throw new Error("Activation failed");
      }

      router.push("/reviewer/login");
    } catch {
      setError("Activation failed. Please try again.");
    } finally {
      setIsSubmitting(false);
    }
  };

  if (!token) {
    return (
      <RestrictedSecurityShell watermarkText="Confidential — Internal Review">
        <div className="flex min-h-dvh items-center justify-center px-4">
          <div className="w-full max-w-md text-center">
            <h1 className="mb-4 text-2xl font-semibold text-slate-100">
              Invalid Link
            </h1>
            <p className="text-sm text-slate-400">
              This activation link is invalid or expired.
            </p>
          </div>
        </div>
      </RestrictedSecurityShell>
    );
  }

  return (
    <RestrictedSecurityShell watermarkText="Confidential — Internal Review">
      <div className="flex min-h-dvh items-center justify-center px-4">
        <div className="w-full max-w-md">
          <div className="mb-8 text-center">
            <h1 className="mb-2 text-2xl font-semibold text-slate-100">
              Set Password
            </h1>
            <p className="text-sm text-slate-400">
              Please set a new password for your reviewer account.
            </p>
          </div>

          <form
            onSubmit={handleSubmit}
            className="rounded-lg border border-slate-700 bg-slate-800/50 p-6 backdrop-blur-sm"
          >
            <div className="mb-4">
              <label
                htmlFor="new-password"
                className="mb-1 block text-sm font-medium text-slate-300"
              >
                New Password
              </label>
              <input
                id="new-password"
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                autoComplete="new-password"
                className="w-full rounded border border-slate-600 bg-slate-900/50 px-3 py-2 text-slate-100 placeholder-slate-500 focus:border-slate-500 focus:outline-none focus:ring-1 focus:ring-slate-500"
                placeholder="••••••••"
              />
            </div>

            <div className="mb-6">
              <label
                htmlFor="confirm-password"
                className="mb-1 block text-sm font-medium text-slate-300"
              >
                Confirm Password
              </label>
              <input
                id="confirm-password"
                type="password"
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                required
                autoComplete="new-password"
                className="w-full rounded border border-slate-600 bg-slate-900/50 px-3 py-2 text-slate-100 placeholder-slate-500 focus:border-slate-500 focus:outline-none focus:ring-1 focus:ring-slate-500"
                placeholder="••••••••"
              />
            </div>

            <button
              type="submit"
              disabled={isSubmitting}
              className="w-full rounded bg-slate-700 px-4 py-2.5 text-sm font-medium text-slate-100 transition-colors hover:bg-slate-600 focus:outline-none focus:ring-2 focus:ring-slate-500 focus:ring-offset-2 focus:ring-offset-slate-900 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isSubmitting ? "Setting Password..." : "Set Password"}
            </button>

            {error && (
              <div className="mt-4 rounded bg-red-900/20 p-3 text-sm text-red-200 ring-1 ring-red-700">
                {error}
              </div>
            )}
          </form>
        </div>
      </div>
    </RestrictedSecurityShell>
  );
}