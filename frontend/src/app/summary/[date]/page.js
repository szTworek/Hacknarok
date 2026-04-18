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
    <div className="min-h-full px-4 py-6 md:px-8 md:py-8 max-w-5xl mx-auto w-full">
      <Link
        href="/"
        className="inline-flex items-center gap-1 mb-4 text-sm text-zinc-400 hover:text-zinc-100 transition-colors"
      >
        ← Wróć do dashboardu
      </Link>

      <header className="mb-6">
        <p className="text-xs uppercase tracking-wide text-zinc-500">Podsumowanie</p>
        <h1 className="text-2xl md:text-3xl font-bold text-zinc-50">{date}</h1>
      </header>

      {loading && (
        <div className="rounded-xl border border-zinc-800 bg-zinc-900/60 p-8 text-center text-zinc-500">
          Loading...
        </div>
      )}

      {!loading && errorMsg && (
        <div className="rounded-xl border border-zinc-800 bg-zinc-900/60 p-8 text-center">
          <p className="text-sm text-red-400 mb-3">{errorMsg}</p>
          <Link
            href="/"
            className="inline-block rounded-lg bg-zinc-800 px-4 py-2 text-sm text-zinc-200 hover:bg-zinc-700 transition-colors"
          >
            Wróć do dashboardu
          </Link>
        </div>
      )}

      {!loading && record && (
        <div className="rounded-xl border border-zinc-800 bg-zinc-900/60 p-5">
          <RecordDetails record={record} />
        </div>
      )}
    </div>
  );
}
