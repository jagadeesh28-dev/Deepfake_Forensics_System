import * as React from "react";

export function Card({
  title,
  description,
  children,
}: {
  title?: string;
  description?: string;
  children: React.ReactNode;
}) {
  return (
    <section className="rounded-2xl bg-white/90 p-6 shadow-sm ring-1 ring-slate-200/80 sm:p-8">
      {(title || description) && (
        <header className="mb-4 space-y-1">
          {title && (
            <h1 className="text-2xl font-semibold tracking-tight text-slate-900">
              {title}
            </h1>
          )}
          {description && (
            <p className="text-sm leading-6 text-slate-700">{description}</p>
          )}
        </header>
      )}
      {children}
    </section>
  );
}

