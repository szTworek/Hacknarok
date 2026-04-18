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
    <div className="min-h-full px-4 py-6 md:px-8 md:py-8 max-w-7xl mx-auto w-full">
      <header className="mb-6">
        <h1 className="text-2xl md:text-3xl font-bold text-zinc-50">
          System Analizy Stanow Psychofizycznych
        </h1>
        <p className="text-sm text-zinc-400 mt-1">
          Sledz codzienne wyniki i trend sub-score&apos;ow.
        </p>
      </header>

      {loadError && (
        <div className="mb-4 rounded-lg border border-red-900 bg-red-950/50 p-3 text-sm text-red-300">
          {loadError}
        </div>
      )}

      <div className="grid gap-4 md:grid-cols-2 mb-4">
        {loading ? (
          <div className="rounded-xl border border-zinc-800 bg-zinc-900/60 p-8 text-center text-zinc-500">
            Loading timeline...
          </div>
        ) : (
          <Heatmap records={records} onDayClick={handleDayClick} />
        )}

        {!loading && records.length > 0 ? (
          <TrendChart records={records} />
        ) : (
          <div className="rounded-xl border border-zinc-800 bg-zinc-900/60 p-8 text-center text-zinc-500">
            {loading ? "Loading trend..." : "Brak danych do wykresu."}
          </div>
        )}
      </div>

      {!loading && (todayRecord ? <TodaySummary record={todayRecord} /> : <TodayAnalysisCta />)}
    </div>
  );
}
