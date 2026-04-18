"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { getDay } from "../../api-client";
import { RecordDetails } from "../../../components/scoreDisplay";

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
    <div className="min-h-full px-4 py-6 md:px-8 md:py-8">
      <div className="mx-auto flex w-full max-w-6xl flex-col gap-6">
        <Link
          href="/"
          className="inline-flex items-center gap-2 text-sm text-slate-600 transition-colors hover:text-emerald-800"
        >
          ← Wróć do dashboardu
        </Link>

        <header className="rounded-[1.75rem] border border-emerald-100 bg-white/85 p-6 shadow-[0_12px_40px_rgba(22,101,52,0.08)] backdrop-blur">
          <p className="text-xs font-semibold uppercase tracking-[0.24em] text-emerald-700">
            Moodlyse report
          </p>
          <h1 className="mt-2 text-3xl font-semibold text-slate-900">{date}</h1>
          <p className="mt-3 text-sm leading-6 text-slate-600">
            Szczegółowe podsumowanie dziennego wyniku oraz surowych sygnałów wejściowych.
          </p>
        </header>

        {loading && (
          <div className="rounded-[1.75rem] border border-emerald-100 bg-white/85 p-8 text-center text-slate-500 shadow-[0_12px_40px_rgba(22,101,52,0.08)]">
            Loading...
          </div>
        )}

        {!loading && errorMsg && (
          <div className="rounded-[1.75rem] border border-rose-200 bg-white/85 p-8 text-center shadow-[0_12px_40px_rgba(22,101,52,0.08)]">
            <p className="mb-4 text-sm text-rose-700">{errorMsg}</p>
            <Link
              href="/"
              className="inline-flex items-center justify-center rounded-xl bg-emerald-600 px-4 py-2.5 text-sm font-medium text-white transition-colors hover:bg-emerald-500"
            >
              Wróć do dashboardu
            </Link>
          </div>
        )}

        {!loading && record && (
          <div className="rounded-[1.75rem] border border-emerald-100 bg-white/85 p-5 shadow-[0_12px_40px_rgba(22,101,52,0.08)] backdrop-blur">
            <RecordDetails record={record} />
          </div>
        )}
      </div>
    </div>
  );
}

// Made with Bob
