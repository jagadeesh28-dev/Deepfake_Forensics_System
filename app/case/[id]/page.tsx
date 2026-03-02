import { AppFrame } from "../../_components/AppFrame";
import { Card } from "../../_components/ui/Card";
import { StatusBadge } from "../../_components/StatusBadge";
import { getMockStatus } from "../../_lib/mockCase";
import { ButtonLink } from "../../_components/ui/Button";

export default async function CaseStatusPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  const status = getMockStatus();

  return (
    <AppFrame>
      <div className="relative">
        {/* Subtle page watermark in addition to the global overlay */}
        <div
          aria-hidden="true"
          className="pointer-events-none absolute inset-0 -z-10 flex items-center justify-center"
        >
          <div className="select-none text-slate-200/60 text-[10px] sm:text-xs rotate-[-18deg] tracking-[0.4em] uppercase">
            Confidential — Case Review
          </div>
        </div>

        <Card
          title="Case Status"
          description="For your safety, review details are not shown here."
        >
          <div className="text-sm font-semibold text-slate-900">
            Your Submission
          </div>

          <dl className="mt-3 grid gap-4">
            <div className="rounded-2xl bg-slate-50 p-4 ring-1 ring-slate-200">
              <dt className="text-xs font-medium text-slate-600">Case ID</dt>
              <dd className="mt-2 inline-flex rounded-lg bg-white px-3 py-2 font-mono text-sm text-slate-900 ring-1 ring-slate-200">
                {id}
              </dd>
            </div>

            <div className="flex items-center justify-between gap-4 rounded-2xl bg-slate-50 p-4 ring-1 ring-slate-200">
              <dt className="text-sm font-medium text-slate-700">Status</dt>
              <dd>
                <StatusBadge status={status} />
              </dd>
            </div>
          </dl>

          <p className="mt-5 text-sm leading-6 text-slate-700">
            For safety, you don’t need to revisit content unless you choose to.
          </p>

          {/* In the real system this button would appear only after backend status is "Review Completed". */}
          {status === "Review Completed" && (
            <div className="mt-6">
              <ButtonLink href={`/case/${encodeURIComponent(id)}/confirm`}>
                Confirm Review Results
              </ButtonLink>
            </div>
          )}
        </Card>
      </div>
    </AppFrame>
  );
}

