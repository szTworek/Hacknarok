"use client";

import Link from "next/link";

export default function TodayAnalysisCta() {
  return (
    <div className="rounded-[1.75rem] border border-emerald-100 bg-white/85 p-6 text-center shadow-[0_12px_40px_rgba(22,101,52,0.08)] backdrop-blur">
      <div className="mx-auto max-w-2xl">
        <p className="text-xs font-semibold uppercase tracking-[0.24em] text-emerald-700">
          Today's action
        </p>
        <h2 className="mt-2 text-2xl font-semibold text-slate-900">Dzisiejsza analiza</h2>
        <p className="mt-3 text-sm leading-6 text-slate-600">
          Nagraj 2-minutowe wideo, żeby sprawdzić swój dzisiejszy poziom energii, obciążenia i
          dobrostanu. Po zakończeniu automatycznie zobaczysz szczegółowe podsumowanie.
        </p>
        <div className="mt-6 flex flex-col items-center justify-center gap-3 sm:flex-row">
          <Link
            href="/analyze"
            className="inline-flex items-center justify-center rounded-xl bg-emerald-600 px-5 py-3 text-sm font-medium text-white transition-colors hover:bg-emerald-500"
          >
            Rozpocznij analizę
          </Link>
          <span className="rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-800">
            Czas nagrania: około 2 min
          </span>
        </div>
      </div>
    </div>
  );
}

// Made with Bob
