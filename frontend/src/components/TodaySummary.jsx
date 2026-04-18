"use client";

import Link from "next/link";
import { RecordDetails } from "./scoreDisplay";

export default function TodaySummary({ record }) {
  return (
    <div className="rounded-xl border border-zinc-800 bg-zinc-900/60 p-4">
      <div className="flex items-start justify-between mb-4">
        <div>
          <p className="text-xs uppercase tracking-wide text-zinc-500">Dzisiaj</p>
          <h2 className="text-lg font-semibold text-zinc-100">{record.date}</h2>
        </div>
        <Link
          href={`/summary/${record.date}`}
          className="rounded-lg bg-zinc-800 px-3 py-1.5 text-xs font-medium text-zinc-200 hover:bg-zinc-700 transition-colors"
        >
          Pełna strona →
        </Link>
      </div>
      <RecordDetails record={record} />
    </div>
  );
}
