"use client";

import { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Heatmap from "../components/Heatmap";
import TrendChart from "../components/TrendChart";
import TodaySummary from "../components/TodaySummary";
import TodayAnalysisCta from "../components/TodayAnalysisCta";
import DayQuestions from "../components/DayQuestions";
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
      setLoadError(err?.message || "Couldn't load timeline.");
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
      {loadError && (
        <div className="mb-4 brutal-panel bg-[#f7d8cf] p-3 text-sm text-[#8a3a26] animate-fade-in">
          {loadError}
        </div>
      )}

      {!loading && !todayRecord && <TodayAnalysisCta />}

      <div className="flex flex-col gap-4 mb-4">
        {loading ? (
          <div className="card p-8 text-center text-[var(--subtle)] animate-fade-in">
            Loading timeline...
          </div>
        ) : (
          <div className="animate-fade-in-up">
            <Heatmap records={records} onDayClick={handleDayClick} />
          </div>
        )}

        {!loading && records.length > 0 ? (
          <div className="animate-fade-in-up anim-delay-75">
            <TrendChart records={records} />
          </div>
        ) : (
          <div className="card p-8 text-center text-[var(--subtle)] animate-fade-in">
            {loading ? "Loading trend..." : "No data yet."}
          </div>
        )}
      </div>

      {!loading && todayRecord && (
        <>
          <div className="animate-fade-in-up anim-delay-150">
            <TodaySummary record={todayRecord} />
          </div>
          <div className="animate-fade-in-up anim-delay-225">
            <DayQuestions date={todayRecord.date} />
          </div>
        </>
      )}
    </div>
  );
}
