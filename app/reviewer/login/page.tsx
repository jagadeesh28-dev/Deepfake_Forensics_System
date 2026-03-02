"use client";

import * as React from "react";
import { useRouter } from "next/navigation";
import { RestrictedSecurityShell } from "../../_components/RestrictedSecurityShell";
import { useAuth } from "../../../src/auth/AuthContext";

/**
 * Reviewer login page.
 * Frontend-only mock authentication.
 * In production, this would call: POST /reviewer/login
 */
export default function ReviewerLoginPage() {
  const router = useRouter();
  const { login } = useAuth();
  const [email, setEmail] = React.useState("");
  const [password, setPassword] = React.useState("");
  const [isSubmitting, setIsSubmitting] = React.useState(false);
  const [error, setError] = React.useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);
    setError(null);

    try {
      const res = await fetch("http://localhost:8000/api/auth/login/reviewer", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
      });

      if (!res.ok) {
        throw new Error("Invalid credentials");
      }

      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.detail || "Invalid credentials");
      }

      if (data.must_reset_password) {
        router.push("/reviewer/activate");
        return;
      }

      // Persist token and role, then update context
      const token = data.access_token || data.token || null;
      const role = (data.role || "").toLowerCase();
      localStorage.setItem("token", token ?? "");
      localStorage.setItem("role", role);
      localStorage.setItem("email", email);
      login(token ?? "", { role: role as any, email });

      if (role === "admin") {
        router.push("/admin/dashboard");
      } else {
        router.push("/reviewer/dashboard");
      }
    } catch {
      setError("Login failed. Please check your credentials.");
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <RestrictedSecurityShell watermarkText="Confidential — Internal Review">
      <div className="flex min-h-dvh items-center justify-center px-4">
        <div className="w-full max-w-md">
          <div className="mb-8 text-center">
            <h1 className="mb-2 text-2xl font-semibold text-slate-100">
              Reviewer Access
            </h1>
            <p className="text-sm text-slate-400">
              Assigned reviewers only. Unauthorized access is prohibited and
              logged.
            </p>
          </div>

          <form
            onSubmit={handleSubmit}
            className="rounded-lg border border-slate-700 bg-slate-800/50 p-6 backdrop-blur-sm"
          >
            <div className="mb-4">
              <label
                htmlFor="reviewer-email"
                className="mb-1 block text-sm font-medium text-slate-300"
              >
                Email
              </label>
              <input
                id="reviewer-email"
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                autoComplete="off"
                className="w-full rounded border border-slate-600 bg-slate-900/50 px-3 py-2 text-slate-100 placeholder-slate-500 focus:border-slate-500 focus:outline-none focus:ring-1 focus:ring-slate-500"
                placeholder="reviewer@example.com"
              />
            </div>

            <div className="mb-6">
              <label
                htmlFor="reviewer-password"
                className="mb-1 block text-sm font-medium text-slate-300"
              >
                Password
              </label>
              <input
                id="reviewer-password"
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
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
              {isSubmitting ? "Authenticating..." : "Login"}
            </button>

            {error && (
              <div className="mt-4 rounded bg-red-900/20 p-3 text-sm text-red-200 ring-1 ring-red-700">
                {error}
              </div>
            )}

            <p className="mt-4 text-center text-xs text-slate-500">
              All login attempts are logged and monitored.
            </p>
          </form>
        </div>
      </div>
    </RestrictedSecurityShell>
  );
}
