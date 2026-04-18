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
    <div className="min-h-full px-4 py-6 md:px-8 md:py-8 max-w-7xl mx-auto w-full">
      <Link
        href="/"
        className="inline-flex items-center gap-1 mb-4 text-sm text-zinc-400 hover:text-zinc-100 transition-colors"
      >
        ← Wróć do dashboardu
      </Link>

      <header className="mb-6">
        <h1 className="text-2xl md:text-3xl font-bold text-zinc-50">Nowa analiza</h1>
        <p className="text-sm text-zinc-400 mt-1">
          Nagraj 2 min wideo. Po zakończeniu zostaniesz przeniesiony do podsumowania.
        </p>
      </header>

      <div className="grid gap-4 md:grid-cols-2">
        <Recorder onJobStarted={setActiveJobId} />
        <JobStatus jobId={activeJobId} onDone={handleDone} />
      </div>
    </div>
  );
}
