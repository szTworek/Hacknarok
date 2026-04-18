"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { getTodayQuestions } from "../app/api-client";

export default function TodayAnalysisCta() {
  const [qset, setQset] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;
    getTodayQuestions()
      .then((data) => {
        if (!cancelled) setQset(data);
      })
      .catch((e) => {
        if (!cancelled) setError(e?.message || "couldn't load questions");
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <div className="card p-6 md:p-8 flex flex-col gap-4 mb-4 animate-pop-in">
      <div className="flex flex-col gap-2">
        <h2 className="font-serif-display text-2xl md:text-3xl font-semibold text-[var(--foreground)]">
          No check-in today.
        </h2>
        <p className="text-sm md:text-base text-[var(--muted)]">
          Tell us about your day:
        </p>
      </div>

      {loading && <p className="text-sm text-[var(--muted)] animate-fade-in">Loading questions…</p>}

      {error && !loading && (
        <p className="text-sm text-[#c06450] animate-fade-in">Error: {error}</p>
      )}

      {qset && !loading && !error && (
        <ol className="list-decimal list-inside space-y-2 text-sm md:text-base text-[var(--foreground)] marker:text-[var(--muted)]">
          {qset.questions.map((q, i) => (
            <li
              key={i}
              className="animate-fade-in-up"
              style={{ animationDelay: `${i * 60}ms` }}
            >
              {q}
            </li>
          ))}
        </ol>
      )}

      <div className="flex justify-center md:justify-start pt-2">
        <Link href="/analyze" className="btn-brutal btn-brutal-primary btn-brutal-lg">
          <span>Start</span>
          <span className="link-arrow ml-1">→</span>
        </Link>
      </div>
    </div>
  );
}
