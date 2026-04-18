"use client";

import { useCallback, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import Recorder from "../../components/Recorder";
import JobStatus from "../../components/JobStatus";
import DailyQuestions from "../../components/DailyQuestions";

function todayIso() {
  const d = new Date();
  const yyyy = d.getFullYear();
  const mm = String(d.getMonth() + 1).padStart(2, "0");
  const dd = String(d.getDate()).padStart(2, "0");
  return `${yyyy}-${mm}-${dd}`;
}

export default function AnalyzePage() {
  const router = useRouter();
  const [activeJobId, setActiveJobId] = useState(null);

  const handleDone = useCallback(
    (record) => {
      const date = record?.date ?? todayIso();
      router.replace(`/summary/${date}`);
    },
    [router]
  );

  return (
    <div className="min-h-full px-4 py-6 md:px-8 md:py-8 max-w-7xl mx-auto w-full">
      <Link
        href="/"
        className="group inline-flex items-center gap-1 mb-5 text-sm text-[var(--muted)] hover:text-[var(--foreground)] transition-colors"
      >
        <span className="link-arrow link-arrow-left">←</span>
        <span>Back</span>
      </Link>

      <header className="mb-8 max-w-3xl mx-auto animate-fade-in-up">
        <h1 className="font-serif-display text-3xl md:text-5xl font-semibold text-[var(--foreground)] leading-tight">
          Tell us about your day
        </h1>
        <p className="text-sm md:text-base text-[var(--muted)] mt-2">
          Record a 2-minute video. We&apos;ll take you to the summary when it&apos;s done.
        </p>
      </header>

      <div className="flex flex-col gap-1 max-w-3xl mx-auto animate-fade-in-up anim-delay-75">
          <DailyQuestions />
        {activeJobId ? (
          <JobStatus jobId={activeJobId} onDone={handleDone} />
        ) : (
          <Recorder onJobStarted={setActiveJobId} />
        )}
      </div>
    </div>
  );
}
