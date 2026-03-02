"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { RestrictedSecurityShell } from "../../_components/RestrictedSecurityShell";

export default function AdminLogin() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleLogin = async () => {
    setError("");
    setLoading(true);

    try {
      const res = await fetch("http://localhost:8000/api/auth/login/admin", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ email, password }),
      });

      const data = await res.json();

      if (!res.ok) {
        setError(data.detail || "Login failed");
        setLoading(false);
        return;
      }

      // ✅ STORE TOKEN (only after successful login)
      localStorage.setItem("token", data.access_token);
      localStorage.setItem("role", (data.role || "").toLowerCase());
      localStorage.setItem("email", email);

      // ✅ REDIRECT (will trigger auth check in dashboard)
      router.replace("/admin/dashboard");

    } catch {
      setError("Server error. Try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <RestrictedSecurityShell watermarkText="Admin Access – Confidential">
      <div className="min-h-screen flex items-center justify-center bg-[#0b1220]">
        <div className="bg-[#111827] p-8 rounded-lg w-full max-w-md shadow-xl">
          <h2 className="text-white text-xl font-bold mb-4">Admin Access</h2>

          {error && (
            <div className="bg-red-500/10 text-red-400 p-2 rounded mb-3">
              {error}
            </div>
          )}

          <input
            type="email"
            placeholder="Admin email"
            className="w-full p-2 mb-3 rounded bg-gray-800 text-white"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
          />

          <input
            type="password"
            placeholder="Password"
            className="w-full p-2 mb-4 rounded bg-gray-800 text-white"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />

          <button
            onClick={handleLogin}
            disabled={loading}
            className="w-full bg-blue-600 hover:bg-blue-700 text-white p-2 rounded"
          >
            {loading ? "Logging in..." : "Login"}
          </button>
        </div>
      </div>
    </RestrictedSecurityShell>
  );
}
