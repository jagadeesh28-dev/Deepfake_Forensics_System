"use client";

import * as React from "react";
import { useRouter } from "next/navigation";
import { AppFrame } from "../_components/AppFrame";
import { Card } from "../_components/ui/Card";
import { Button } from "../_components/ui/Button";

export default function UploadPage() {
  const router = useRouter();
  const [email, setEmail] = React.useState("");
  const [otp, setOtp] = React.useState("");
  const [file, setFile] = React.useState<File | null>(null);
  const [consent, setConsent] = React.useState(false);
  const [step, setStep] = React.useState<"email" | "otp" | "upload">("email");
  const [error, setError] = React.useState("");

  const sendOtp = async () => {
    setError("");
    if (!consent) {
      setError("You must give consent before continuing.");
      return;
    }

    if (!email) {
      setError("Email is required");
      return;
    }

    try {
      const res = await fetch("http://localhost:8000/api/otp/send", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email }),
      });

      if (!res.ok) {
        setError("Failed to send OTP");
        return;
      }

      setStep("otp");
    } catch (err) {
      setError("Server error while sending OTP");
    }
  };

  const verifyOtp = async () => {
    setError("");
    if (!otp) {
      setError("OTP is required");
      return;
    }

    try {
      const res = await fetch("http://localhost:8000/api/otp/verify", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, otp }),
      });

      const data = await res.json();

      if (!res.ok) {
        setError(data.detail || "Invalid OTP");
        return;
      }

      setStep("upload");
    } catch (err) {
      setError("Server error while verifying OTP");
    }
  };

  const uploadFile = async () => {
    setError("");
    // Ensure OTP verified and consent + file present
    if (step !== "upload") {
      setError("OTP not verified");
      return;
    }

    if (!file || !consent) {
      setError("File and consent are required");
      return;
    }

    if (!email) {
      setError("Email is required");
      return;
    }

    const formData = new FormData();
    formData.append("email", email);
    formData.append("file", file);

    try {
      const res = await fetch("http://127.0.0.1:8000/api/upload", {
        method: "POST",
        body: formData,
      });

      const data = await res.json();

      if (!res.ok) {
        setError(data.detail || "Upload failed");
        return;
      }

      alert(`Upload successful. Case ID: ${data.case_id}`);
    } catch (err) {
      setError("Upload failed. Backend not reachable.");
    }
  };

  return (
    <AppFrame>
      <Card title="Submit Media" description="Upload an image or video for forensic review.">
        <div className="space-y-5">
          <div className="rounded-2xl bg-amber-50 p-4 ring-1 ring-amber-200">
            <div className="text-sm font-semibold text-amber-900">Please submit responsibly</div>
            <div className="mt-1 text-sm text-amber-900/80">
              Only submit content that belongs to you or you have permission to submit.
            </div>
          </div>

          <div className="space-y-2">
            <label className="text-sm font-semibold text-slate-900">Email</label>
            <input
              type="email"
              value={email}
              onChange={(ev) => setEmail(ev.target.value)}
              className="block w-full rounded-xl bg-white px-3 py-2 text-sm ring-1 ring-slate-200 focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="your@email.com"
            />
          </div>

          <div className="space-y-2">
            <label className="flex items-center gap-2">
              <input
                type="checkbox"
                checked={consent}
                onChange={(e) => setConsent(e.target.checked)}
                className="h-4 w-4 rounded border-slate-300 text-blue-600 focus:ring-blue-500"
              />
              <span className="text-sm text-slate-700">
                I confirm this content belongs to me or I have permission
              </span>
            </label>
          </div>

          {step === "email" && (
            <div className="pt-1">
              <Button onClick={sendOtp} className="w-full sm:w-auto" disabled={!email}>
                Send OTP
              </Button>
            </div>
          )}

          {step === "otp" && (
            <>
              <div className="space-y-2">
                <label className="text-sm font-semibold text-slate-900">OTP</label>
                <input
                  type="text"
                  value={otp}
                  onChange={(ev) => setOtp(ev.target.value)}
                  className="block w-full rounded-xl bg-white px-3 py-2 text-sm ring-1 ring-slate-200 focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="Enter OTP"
                />
              </div>
              <div className="pt-1">
                <Button onClick={verifyOtp} className="w-full sm:w-auto" disabled={!otp}>
                  Verify OTP
                </Button>
              </div>
            </>
          )}

          {step === "upload" && (
            <>
              <div className="space-y-2">
                <label className="text-sm font-semibold text-slate-900">File (image or video)</label>
                <input
                  type="file"
                  accept="image/*,video/*"
                  onChange={(e) => setFile(e.target.files?.[0] || null)}
                  className="block w-full rounded-xl bg-white px-3 py-2 text-sm ring-1 ring-slate-200 focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>

              <div className="pt-1">
                <Button onClick={uploadFile} className="w-full sm:w-auto">
                  Upload
                </Button>
              </div>
            </>
          )}

          {error && (
            <div className="rounded-xl bg-red-50 p-3 text-sm text-red-700 ring-1 ring-red-200">{error}</div>
          )}
        </div>
      </Card>
    </AppFrame>
  );
}

