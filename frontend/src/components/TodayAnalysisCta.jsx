"use client";

import Link from "next/link";

export default function TodayAnalysisCta() {
  return (
    <div className="rounded-xl border border-zinc-800 bg-zinc-900/60 p-6 flex flex-col items-center gap-3 text-center">
      <h2 className="text-lg font-semibold text-zinc-100">Dzisiejsza analiza</h2>
      <p className="text-sm text-zinc-400 max-w-md">
        Nagraj 2-minutowe wideo, żeby zmierzyć swój dzisiejszy stan psychofizyczny.
      </p>
      <Link
        href="/analyze"
        className="rounded-lg bg-emerald-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-emerald-500 transition-colors"
      >
        Rozpocznij analizę
      </Link>
    </div>
  );
}
