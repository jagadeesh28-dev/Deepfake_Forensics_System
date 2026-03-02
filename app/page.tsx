import { AppFrame } from "./_components/AppFrame";
import { ButtonLink } from "./_components/ui/Button";
import { Card } from "./_components/ui/Card";

export default function Home() {
  return (
    <AppFrame footerNote="Files are reviewed securely and deleted after processing.">
      <div className="flex min-h-[calc(100dvh-160px)] items-center justify-center py-6">
        <div className="w-full max-w-2xl">
          <Card
            title="Deepfake Shield"
            description="A secure platform to submit media for forensic review. No login required."
          >
            <p className="text-sm text-slate-700">
              Your privacy is respected. <span className="font-medium">No login required.</span>
            </p>

            <div className="mt-6 grid gap-3 sm:grid-cols-2">
              <ButtonLink href="/upload" className="w-full">
                Submit Media
              </ButtonLink>
              <ButtonLink href="/case" variant="secondary" className="w-full">
                Track Case
              </ButtonLink>
            </div>

            <div className="mt-6 border-t border-slate-200/70 pt-4">
              <p className="text-xs leading-5 text-slate-600">
                If you are in immediate danger, prioritize your local emergency services.
                This tool is designed for minimal, victim-controlled steps.
              </p>
            </div>
          </Card>
        </div>
      </div>
    </AppFrame>
  );
}
