"use client";

import { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Heatmap from "../components/Heatmap";
import TrendChart from "../components/TrendChart";
import TodaySummary from "../components/TodaySummary";
import TodayAnalysisCta from "../components/TodayAnalysisCta";
import { getTimeline } from "./api-client";

function todayIso() {
  const d = new Date();
  const yyyy = d.getFullYear();
  const mm = String(d.getMonth() + 1).padStart(2, "0");
  const dd = String(d.getDate()).padStart(2, "0");
  return `${yyyy}-${mm}-${dd}`;
}

export default function Home() {
  const router = useRouter();
  const [records, setRecords] = useState([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState(null);

  const refetchTimeline = useCallback(async () => {
    try {
      const { records } = await getTimeline();
      setRecords(records);
      setLoadError(null);
    } catch (err) {
      setLoadError(err?.message || "Nie udalo sie pobrac timeline (backend offline?)");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refetchTimeline();
  }, [refetchTimeline]);

  const handleDayClick = useCallback(
    (date) => {
      router.push(`/summary/${date}`);
    },
    [router]
  );

  const today = todayIso();
  const todayRecord = records.find((r) => r.date === today);

  return (
    <div className="min-h-full px-4 py-6 md:px-8 md:py-8">
      <div className="mx-auto flex w-full max-w-7xl flex-col gap-6">
        <header className="relative overflow-hidden rounded-[2rem] border border-emerald-200/70 bg-white/80 p-6 shadow-[0_20px_60px_rgba(22,101,52,0.10)] backdrop-blur md:p-8">
          <div className="absolute inset-y-0 right-0 hidden w-1/3 bg-[radial-gradient(circle_at_center,_rgba(74,222,128,0.20),_transparent_60%)] md:block" />
          <div className="relative flex flex-col gap-6 md:flex-row md:items-center md:justify-between">
            <div className="max-w-3xl">
              <div className="mb-4 inline-flex items-center gap-3 rounded-full border border-emerald-200 bg-emerald-50/80 px-3 py-1 text-xs font-medium uppercase tracking-[0.2em] text-emerald-700">
                <span className="h-2 w-2 rounded-full bg-emerald-500" />
                Daily wellbeing intelligence
              </div>
              <h1 className="text-3xl font-semibold tracking-tight text-slate-900 md:text-5xl">
                Moodlyse
              </h1>
              <p className="mt-3 max-w-2xl text-sm leading-6 text-slate-600 md:text-base">
                Monitoruj codzienne samopoczucie, trendy obciążenia psychofizycznego i
                szybciej wychwytuj zmiany w energii, stresie oraz koncentracji.
              </p>
              <div className="mt-5 flex flex-wrap gap-3 text-xs text-slate-600 md:text-sm">
                <span className="rounded-full border border-emerald-200 bg-emerald-50 px-3 py-1.5">
                  60 dni historii
                </span>
                <span className="rounded-full border border-emerald-200 bg-emerald-50 px-3 py-1.5">
                  Klikalna heatmapa
                </span>
                <span className="rounded-full border border-emerald-200 bg-emerald-50 px-3 py-1.5">
                  Dzienne podsumowanie
                </span>
              </div>
            </div>

            <div className="flex flex-col items-start gap-3 md:items-end">
              <div className="flex h-24 w-24 items-center justify-center rounded-3xl border-2 border-dashed border-emerald-300 bg-emerald-50 text-sm font-semibold tracking-[0.25em] text-emerald-700 shadow-inner">
                LOGO
              </div>
              <div className="rounded-2xl border border-emerald-100 bg-emerald-50/70 px-4 py-3 text-sm text-slate-700">
                <p className="font-medium text-emerald-800">Dzisiejszy status</p>
                <p className="mt-1">
                  {todayRecord
                    ? `Analiza dla ${today} jest już dostępna.`
                    : "Brak analizy na dziś — uruchom nowy pomiar."}
                </p>
              </div>
            </div>
          </div>
        </header>

        {loadError && (
          <div className="rounded-2xl border border-rose-200 bg-rose-50/90 p-4 text-sm text-rose-700 shadow-sm">
            {loadError}
          </div>
        )}

        <section className="grid gap-4 xl:grid-cols-[1.25fr_0.95fr]">
          {loading ? (
            <div className="rounded-[1.75rem] border border-emerald-100 bg-white/80 p-8 text-center text-slate-500 shadow-[0_12px_40px_rgba(22,101,52,0.08)]">
              Loading timeline...
            </div>
          ) : (
            <Heatmap records={records} onDayClick={handleDayClick} />
          )}

          {!loading && records.length > 0 ? (
            <TrendChart records={records} />
          ) : (
            <div className="rounded-[1.75rem] border border-emerald-100 bg-white/80 p-8 text-center text-slate-500 shadow-[0_12px_40px_rgba(22,101,52,0.08)]">
              {loading ? "Loading trend..." : "Brak danych do wykresu."}
            </div>
          )}
        </section>

        {!loading && (
          <section>{todayRecord ? <TodaySummary record={todayRecord} /> : <TodayAnalysisCta />}</section>
        )}
      </div>
    </div>
  );
}

// Made with Bob
