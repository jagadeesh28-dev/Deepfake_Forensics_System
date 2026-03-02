import * as React from "react";

export function AppFrame({
  children,
  footerNote,
}: {
  children: React.ReactNode;
  footerNote?: string;
}) {
  return (
    <div className="min-h-dvh">
      <header className="border-b border-slate-200/70 bg-white/80 backdrop-blur-sm">
        <div className="mx-auto flex max-w-3xl items-center justify-between px-4 py-6">
          <div className="space-y-1">
            <div className="text-sm font-semibold tracking-wide text-slate-900">
              Deepfake Shield
            </div>
            <div className="text-xs text-slate-600">
              Victim-safe forensic reporting (frontend prototype)
            </div>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-3xl px-4 py-10">{children}</main>

      <footer className="border-t border-slate-200/70 bg-white/80 backdrop-blur-sm">
        <div className="mx-auto max-w-3xl px-4 py-5 text-xs text-slate-600">
          <div className="mb-4 h-px w-full bg-slate-200/70" />
          {footerNote ?? "Files are reviewed securely and deleted after processing."}
        </div>
      </footer>
    </div>
  );
}

