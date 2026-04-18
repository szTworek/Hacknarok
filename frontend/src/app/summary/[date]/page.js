"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { getDay } from "../../api-client";
import { RecordDetails } from "../../../components/scoreDisplay";
import DayQuestions from "../../../components/DayQuestions";

export default function SummaryPage() {
  const params = useParams();
  const date = params?.date;
  const [record, setRecord] = useState(null);
  const [loading, setLoading] = useState(true);
  const [errorMsg, setErrorMsg] = useState(null);

  useEffect(() => {
    if (!date) return;
    setLoading(true);
    setErrorMsg(null);
    getDay(date)
      .then((r) => {
        if (r === null) setErrorMsg("Brak analizy dla tego dnia.");
        setRecord(r);
      })
      .catch((err) => setErrorMsg(err?.message || "Nie udało się pobrać rekordu."))
      .finally(() => setLoading(false));
  }, [date]);

  return (
    <div className="min-h-full px-4 py-6 md:px-8 md:py-8 max-w-5xl mx-auto w-full">
      <Link
        href="/"
        className="inline-flex items-center gap-1 mb-5 text-sm text-[var(--muted)] hover:text-[var(--foreground)] transition-colors"
      >
        ← Wróć do dashboardu
      </Link>

      <header className="mb-8">
        <p className="text-xs uppercase tracking-wide text-[var(--subtle)]">Podsumowanie</p>
        <h1 className="font-serif-display text-3xl md:text-5xl font-semibold text-[var(--foreground)] leading-tight mt-1">
          {date}
        </h1>
      </header>

      {loading && (
        <div className="card p-8 text-center text-[var(--subtle)]">
          Loading...
        </div>
      )}

      {!loading && errorMsg && (
        <div className="card p-8 text-center">
          <p className="text-sm text-[#c06450] mb-4">{errorMsg}</p>
          <Link
            href="/"
            className="inline-block rounded-full bg-[var(--accent-yellow)] px-5 py-2 text-sm font-semibold text-[var(--foreground)] hover:bg-[var(--accent-yellow-hover)] transition-colors"
          >
            Wróć do dashboardu
          </Link>
        </div>
      )}

      {!loading && record && (
        <>
          <div className="card p-6">
            <RecordDetails record={record} />
          </div>
          <DayQuestions date={date} />
        </>
      )}
    </div>
  );
}
