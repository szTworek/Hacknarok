"use client";

import { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Heatmap from "../components/Heatmap";
import TrendChart from "../components/TrendChart";
import TodaySummary from "../components/TodaySummary";
import TodayAnalysisCta from "../components/TodayAnalysisCta";
import DailyQuestions from "../components/DailyQuestions";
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
      <header className="mb-8">
        <h1 className="font-serif-display text-3xl md:text-5xl font-semibold text-[var(--foreground)] leading-tight">
          System Analizy Stanow Psychofizycznych
        </h1>
        <p className="text-sm md:text-base text-[var(--muted)] mt-2">
          Sledz codzienne wyniki i trend sub-score&apos;ow.
        </p>
      </header>

      {loadError && (
        <div className="mb-4 rounded-2xl border border-[var(--danger)]/40 bg-[#f7d8cf] p-3 text-sm text-[#8a3a26]">
          {loadError}
        </div>
      )}

      <div className="grid gap-4 md:grid-cols-2 mb-4">
        {loading ? (
          <div className="card p-8 text-center text-[var(--subtle)]">
            Loading timeline...
          </div>
        ) : (
          <Heatmap records={records} onDayClick={handleDayClick} />
        )}

        {!loading && records.length > 0 ? (
          <TrendChart records={records} />
        ) : (
          <div className="card p-8 text-center text-[var(--subtle)]">
            {loading ? "Loading trend..." : "Brak danych do wykresu."}
          </div>
        )}
      </div>

      <DailyQuestions />

      {!loading && (todayRecord ? <TodaySummary record={todayRecord} /> : <TodayAnalysisCta />)}
    </div>
  );
}
