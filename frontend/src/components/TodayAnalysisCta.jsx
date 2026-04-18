"use client";

import Link from "next/link";

export default function TodayAnalysisCta() {
  return (
    <div className="card p-8 flex flex-col items-center gap-4 text-center">
      <h2 className="font-serif-display text-2xl font-semibold text-[var(--foreground)]">
        Dzisiejsza analiza
      </h2>
      <p className="text-sm text-[var(--muted)] max-w-md">
        Nagraj 2-minutowe wideo, żeby zmierzyć swój dzisiejszy stan psychofizyczny.
      </p>
      <Link href="/analyze" className="btn-brutal btn-brutal-primary btn-brutal-lg">
        Rozpocznij analizę
      </Link>
    </div>
  );
}
