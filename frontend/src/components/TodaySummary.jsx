"use client";

import Link from "next/link";
import { RecordDetails } from "./scoreDisplay";

export default function TodaySummary({ record }) {
  return (
    <div className="card p-6">
      <div className="flex items-start justify-between mb-5">
        <div>
          <p className="text-xs uppercase tracking-wide text-[var(--subtle)]">Dzisiaj</p>
          <h2 className="font-serif-display text-2xl font-semibold text-[var(--foreground)] mt-1">
            {record.date}
          </h2>
        </div>
        <Link
          href={`/summary/${record.date}`}
          className="rounded-full border border-[var(--border)] bg-[var(--surface-muted)] px-4 py-2 text-xs font-medium text-[var(--foreground)] hover:bg-[var(--accent-yellow)] hover:border-[var(--accent-yellow)] transition-colors"
        >
          Pełna strona →
        </Link>
      </div>
      <RecordDetails record={record} />
    </div>
  );
}
