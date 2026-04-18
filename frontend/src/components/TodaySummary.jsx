"use client";

import Link from "next/link";
import { RecordDetails } from "./scoreDisplay";

export default function TodaySummary({ record }) {
  return (
    <div className="rounded-[1.75rem] border border-emerald-100 bg-white/85 p-5 shadow-[0_12px_40px_rgba(22,101,52,0.08)] backdrop-blur">
      <div className="mb-5 flex flex-col gap-4 md:flex-row md:items-start md:justify-between">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.24em] text-emerald-700">
            Today's summary
          </p>
          <h2 className="mt-2 text-2xl font-semibold text-slate-900">{record.date}</h2>
          <p className="mt-1 text-sm text-slate-600">
            Najnowszy zapis samopoczucia i sygnałów wejściowych dla bieżącego dnia.
          </p>
        </div>
        <Link
          href={`/summary/${record.date}`}
          className="inline-flex items-center justify-center rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-2 text-sm font-medium text-emerald-800 transition-colors hover:bg-emerald-100"
        >
          Pełna strona →
        </Link>
      </div>
      <RecordDetails record={record} />
    </div>
  );
}

// Made with Bob
