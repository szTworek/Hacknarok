"use client";

import { useEffect, useState } from "react";
import { getQuestionsByDate } from "../app/api-client";

export default function DayQuestions({ date }) {
  const [qset, setQset] = useState(null);
  const [loading, setLoading] = useState(true);
  const [errorMsg, setErrorMsg] = useState(null);

  useEffect(() => {
    if (!date) return;
    let cancelled = false;
    setLoading(true);
    setErrorMsg(null);
    getQuestionsByDate(date)
      .then((data) => {
        if (!cancelled) setQset(data);
      })
      .catch((e) => {
        if (!cancelled) setErrorMsg(e?.message || "couldn't load questions");
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [date]);

  if (loading) {
    return (
      <div className="card p-5 mt-4">
        <p className="text-sm text-[var(--subtle)]">Loading questions…</p>
      </div>
    );
  }

  if (errorMsg) {
    return (
      <div className="card p-5 mt-4">
        <p className="text-sm text-[#c06450]">Error: {errorMsg}</p>
      </div>
    );
  }

  if (!qset) {
    return (
      <div className="card p-5 mt-4">
        <p className="text-xs uppercase tracking-wide text-[var(--subtle)] mb-1">Questions</p>
        <p className="text-sm text-[var(--subtle)]">No questions.</p>
      </div>
    );
  }

  return (
    <div className="card p-6 mt-4 animate-fade-in-up">
      <p className="text-xs uppercase tracking-wide text-[var(--subtle)] mb-3">Questions</p>
      <ol className="list-decimal list-inside space-y-2 text-sm md:text-base text-[var(--foreground)] marker:text-[var(--muted)] mb-5">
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

      <p className="text-xs uppercase tracking-wide text-[var(--subtle)] mb-2">
        Summary
      </p>
      {qset.answer_summary ? (
        <p className="text-sm md:text-base text-[var(--foreground)] leading-relaxed animate-fade-in">
          {qset.answer_summary}
        </p>
      ) : (
        <p className="text-sm text-[var(--subtle)] italic">
          No answer yet — record a video to generate a summary.
        </p>
      )}
    </div>
  );
}
