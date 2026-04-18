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
        if (!cancelled) setErrorMsg(e?.message || "nie udało się pobrać pytań");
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
        <p className="text-sm text-[var(--subtle)]">Ładowanie pytań…</p>
      </div>
    );
  }

  if (errorMsg) {
    return (
      <div className="card p-5 mt-4">
        <p className="text-sm text-[#c06450]">Błąd: {errorMsg}</p>
      </div>
    );
  }

  if (!qset) {
    return (
      <div className="card p-5 mt-4">
        <p className="text-xs uppercase tracking-wide text-[var(--subtle)] mb-1">Pytania dnia</p>
        <p className="text-sm text-[var(--subtle)]">Brak pytań dla tego dnia.</p>
      </div>
    );
  }

  return (
    <div className="card p-6 mt-4">
      <p className="text-xs uppercase tracking-wide text-[var(--subtle)] mb-3">Pytania dnia</p>
      <ol className="list-decimal list-inside space-y-2 text-sm md:text-base text-[var(--foreground)] marker:text-[var(--muted)] mb-5">
        {qset.questions.map((q, i) => (
          <li key={i}>{q}</li>
        ))}
      </ol>

      <p className="text-xs uppercase tracking-wide text-[var(--subtle)] mb-2">
        Streszczenie odpowiedzi
      </p>
      {qset.answer_summary ? (
        <p className="text-sm md:text-base text-[var(--foreground)] leading-relaxed">
          {qset.answer_summary}
        </p>
      ) : (
        <p className="text-sm text-[var(--subtle)] italic">
          Brak odpowiedzi — nagraj wideo, żeby wygenerować podsumowanie.
        </p>
      )}
    </div>
  );
}
