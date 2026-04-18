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
          className="btn-brutal btn-brutal-outline btn-brutal-sm"
        >
          Pełna strona →
        </Link>
      </div>
      <RecordDetails record={record} />
    </div>
  );
}
