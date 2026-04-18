"use client";

import { useEffect, useState } from "react";
import { getTodayQuestions } from "../app/api-client";

export default function DailyQuestions() {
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
        if (!cancelled) setError(e.message || "couldn't load questions");
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <div className="card p-5 md:p-6 mb-4 animate-fade-in-up">
      <h2 className="font-serif-display text-lg md:text-xl font-semibold text-[var(--foreground)] mb-3">
        Today&apos;s questions
      </h2>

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
    </div>
  );
}
