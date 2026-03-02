"use client";

import * as React from "react";
import { useRouter } from "next/navigation";
import { AppFrame } from "../_components/AppFrame";
import { Card } from "../_components/ui/Card";
import { Button } from "../_components/ui/Button";

export default function CaseLookupPage() {
  const router = useRouter();
  const [caseId, setCaseId] = React.useState("");

  function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    const trimmed = caseId.trim();
    if (!trimmed) return;
    router.push(`/case/${encodeURIComponent(trimmed)}`);
  }

  return (
    <AppFrame>
      <Card
        title="Track Case"
        description="Enter your Case ID to check the current status. No login required."
      >
        <form onSubmit={onSubmit} className="space-y-4">
          <div className="space-y-2">
            <label className="text-sm font-medium text-slate-900">
              Case ID
            </label>
            <input
              value={caseId}
              onChange={(ev) => setCaseId(ev.target.value)}
              className="block w-full rounded-xl bg-white px-3 py-2 font-mono text-sm ring-1 ring-slate-200 focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="CASE-ABCDEFGH"
              autoCapitalize="characters"
            />
          </div>
          <Button type="submit" disabled={!caseId.trim()}>
            Check Status
          </Button>
          <p className="text-xs leading-5 text-slate-600">
            This is a frontend-only prototype. Later, this page will retrieve
            your real status from the backend.
          </p>
        </form>
      </Card>
    </AppFrame>
  );
}

