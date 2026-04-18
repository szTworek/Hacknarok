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
        if (!cancelled) setError(e.message || "nie udało się pobrać pytań");
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <div className="card p-5 md:p-6 mb-4">
      <h2 className="font-serif-display text-lg md:text-xl font-semibold text-[var(--foreground)] mb-3">
        Odpowiedz dzisiaj na te pytania:
      </h2>

      {loading && <p className="text-sm text-[var(--muted)]">Ładowanie pytań…</p>}

      {error && !loading && (
        <p className="text-sm text-[#c06450]">Błąd: {error}</p>
      )}

      {qset && !loading && !error && (
        <ol className="list-decimal list-inside space-y-2 text-sm md:text-base text-[var(--foreground)] marker:text-[var(--muted)]">
          {qset.questions.map((q, i) => (
            <li key={i}>{q}</li>
          ))}
        </ol>
      )}
    </div>
  );
}
