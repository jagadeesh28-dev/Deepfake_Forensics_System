"use client";

import * as React from "react";
import { AppFrame } from "../../../_components/AppFrame";
import { Card } from "../../../_components/ui/Card";
import { Button } from "../../../_components/ui/Button";
import { StatusBadge } from "../../../_components/StatusBadge";

type NextStep = "remove" | "analyze" | "";

function WarningCallout() {
  return (
    <div className="rounded-2xl bg-amber-50 p-4 ring-1 ring-amber-200">
      <div className="flex items-start gap-3">
        <span
          aria-hidden="true"
          className="mt-0.5 inline-flex h-9 w-9 items-center justify-center rounded-xl bg-amber-100 text-amber-900 ring-1 ring-amber-200"
        >
          <svg
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            className="h-5 w-5"
          >
            <path d="M12 9v4" />
            <path d="M12 17h.01" />
            <path d="M10.3 3.6l-8.3 14A2 2 0 0 0 3.7 20h16.6a2 2 0 0 0 1.7-2.4l-8.3-14a2 2 0 0 0-3.4 0z" />
          </svg>
        </span>
        <div>
          <div className="text-sm font-semibold text-amber-950">
            Sensitive content — view only if necessary
          </div>
          <div className="mt-1 text-sm text-amber-950/80">
            Content is blurred by default. You can view briefly for 5 seconds.
          </div>
        </div>
      </div>
    </div>
  );
}

export default function VictimConfirmationPage({
  params,
}: {
  params: { id: string };
}) {
  const { id } = params;

  const [revealed, setRevealed] = React.useState(false);
  const [locked, setLocked] = React.useState(false);
  const [thanks, setThanks] = React.useState(false);

  const [q1, setQ1] = React.useState<"yes" | "no" | "">("");
  const [q2, setQ2] = React.useState<"yes" | "no" | "">("");
  const [q3, setQ3] = React.useState<NextStep>("");

  function revealBriefly() {
    if (locked) return;
    setRevealed(true);
    window.setTimeout(() => setRevealed(false), 5000);
  }

  function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!q1 || !q2 || !q3) return;

    // MOCK ONLY: later, POST confirmation responses to backend.
    setLocked(true);
    setThanks(true);
  }

  return (
    <AppFrame>
      <Card
        title="Victim Confirmation"
        description="To reduce harm, content is hidden by default. You can view briefly for 5 seconds."
      >
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl bg-slate-50 p-4 ring-1 ring-slate-200">
          <div className="space-y-1">
            <div className="text-xs font-medium text-slate-600">Case ID</div>
            <div className="font-mono text-sm text-slate-900">{id}</div>
          </div>
          <StatusBadge status="Review Completed" />
        </div>

        <div className="mt-5 space-y-3">
          <WarningCallout />

          <div className="relative overflow-hidden rounded-2xl ring-1 ring-slate-200">
            <div
              className={[
                "flex h-44 items-center justify-center bg-slate-100 text-sm text-slate-600",
                revealed ? "" : "blur-md",
              ].join(" ")}
            >
              {revealed
                ? "Content would display here briefly (no downloads)."
                : "Blurred content placeholder"}
            </div>
          </div>

          <Button type="button" onClick={revealBriefly} disabled={locked}>
            View briefly (5 seconds)
          </Button>

          <p className="text-xs leading-5 text-slate-600">
            Tip: If you feel distressed, you can stop here. No further action is
            required.
          </p>
        </div>

        <form onSubmit={onSubmit} className="mt-6 space-y-5">
          <fieldset disabled={locked} className="space-y-4">
            <div className="rounded-2xl bg-slate-50 p-4 ring-1 ring-slate-200">
              <legend className="text-sm font-semibold text-slate-900">
                1. Is this content related to you?
              </legend>
              <div className="mt-3 flex flex-wrap gap-3">
                <label className="flex items-center gap-2 rounded-xl bg-white px-3 py-2 ring-1 ring-slate-200">
                  <input
                    type="radio"
                    name="q1"
                    value="yes"
                    checked={q1 === "yes"}
                    onChange={() => setQ1("yes")}
                    required
                  />
                  <span className="text-sm text-slate-800">Yes</span>
                </label>
                <label className="flex items-center gap-2 rounded-xl bg-white px-3 py-2 ring-1 ring-slate-200">
                  <input
                    type="radio"
                    name="q1"
                    value="no"
                    checked={q1 === "no"}
                    onChange={() => setQ1("no")}
                  />
                  <span className="text-sm text-slate-800">No</span>
                </label>
              </div>
            </div>

            <div className="rounded-2xl bg-slate-50 p-4 ring-1 ring-slate-200">
              <legend className="text-sm font-semibold text-slate-900">
                2. Was it shared without consent?
              </legend>
              <div className="mt-3 flex flex-wrap gap-3">
                <label className="flex items-center gap-2 rounded-xl bg-white px-3 py-2 ring-1 ring-slate-200">
                  <input
                    type="radio"
                    name="q2"
                    value="yes"
                    checked={q2 === "yes"}
                    onChange={() => setQ2("yes")}
                    required
                  />
                  <span className="text-sm text-slate-800">Yes</span>
                </label>
                <label className="flex items-center gap-2 rounded-xl bg-white px-3 py-2 ring-1 ring-slate-200">
                  <input
                    type="radio"
                    name="q2"
                    value="no"
                    checked={q2 === "no"}
                    onChange={() => setQ2("no")}
                  />
                  <span className="text-sm text-slate-800">No</span>
                </label>
              </div>
            </div>

            <div className="rounded-2xl bg-slate-50 p-4 ring-1 ring-slate-200">
              <legend className="text-sm font-semibold text-slate-900">
                3. What would you like to do next?
              </legend>
              <div className="mt-3 grid gap-3 sm:grid-cols-2">
                <label className="flex items-start gap-2 rounded-xl bg-white px-3 py-3 ring-1 ring-slate-200">
                  <input
                    type="radio"
                    name="q3"
                    value="remove"
                    checked={q3 === "remove"}
                    onChange={() => setQ3("remove")}
                    required
                    className="mt-1"
                  />
                  <span className="text-sm text-slate-800">
                    <span className="font-medium">Help me remove it</span>
                    <span className="block text-xs text-slate-600">
                      In the full system, this would provide the next safe steps
                      to start takedown support.
                    </span>
                  </span>
                </label>
                <label className="flex items-start gap-2 rounded-xl bg-white px-3 py-3 ring-1 ring-slate-200">
                  <input
                    type="radio"
                    name="q3"
                    value="analyze"
                    checked={q3 === "analyze"}
                    onChange={() => setQ3("analyze")}
                    className="mt-1"
                  />
                  <span className="text-sm text-slate-800">
                    <span className="font-medium">Just analyze it</span>
                    <span className="block text-xs text-slate-600">
                      In the full system, this would continue forensic analysis
                      only.
                    </span>
                  </span>
                </label>
              </div>
            </div>
          </fieldset>

          <div className="pt-1">
            <Button type="submit" disabled={locked || !q1 || !q2 || !q3}>
              Submit
            </Button>
          </div>

          {thanks && (
            <div
              role="status"
              aria-live="polite"
              className="rounded-xl bg-emerald-50 p-4 text-sm text-emerald-900 ring-1 ring-emerald-200"
            >
              Thank you. Your responses have been recorded. This form is now
              locked.
            </div>
          )}
        </form>
      </Card>
    </AppFrame>
  );
}

