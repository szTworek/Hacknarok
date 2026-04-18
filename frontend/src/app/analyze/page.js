"use client";

import { useCallback, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import Recorder from "../../components/Recorder";
import JobStatus from "../../components/JobStatus";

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
    <div className="min-h-full px-4 py-6 md:px-8 md:py-8">
      <div className="mx-auto flex w-full max-w-7xl flex-col gap-6">
        <Link
          href="/"
          className="inline-flex items-center gap-2 text-sm text-slate-600 transition-colors hover:text-emerald-800"
        >
          ← Wróć do dashboardu
        </Link>

        <header className="rounded-[1.75rem] border border-emerald-100 bg-white/85 p-6 shadow-[0_12px_40px_rgba(22,101,52,0.08)] backdrop-blur">
          <p className="text-xs font-semibold uppercase tracking-[0.24em] text-emerald-700">
            Moodlyse session
          </p>
          <h1 className="mt-2 text-3xl font-semibold text-slate-900">Nowa analiza</h1>
          <p className="mt-3 max-w-2xl text-sm leading-6 text-slate-600">
            Nagraj 2 minuty wideo. Po zakończeniu przetwarzania zostaniesz automatycznie
            przeniesiony do podsumowania dzisiejszego wyniku.
          </p>
        </header>

        <div className="grid gap-4 xl:grid-cols-[1.1fr_0.9fr]">
          <Recorder onJobStarted={setActiveJobId} />
          <JobStatus jobId={activeJobId} onDone={handleDone} />
        </div>
      </div>
    </div>
  );
}

// Made with Bob
