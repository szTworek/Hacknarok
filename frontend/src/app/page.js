"use client";

import { useCallback, useEffect, useState } from "react";
import Recorder from "../components/Recorder";
import JobStatus from "../components/JobStatus";
import Heatmap from "../components/Heatmap";
import TrendChart from "../components/TrendChart";
import DayDetail from "../components/DayDetail";
import { getTimeline } from "./api-client";

export default function Home() {
  const [records, setRecords] = useState([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState(null);
  const [activeJobId, setActiveJobId] = useState(null);
  const [selectedDate, setSelectedDate] = useState(null);
  const [highlightDate, setHighlightDate] = useState(null);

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

  const handleDone = useCallback(
    async (record) => {
      await refetchTimeline();
      if (record?.date) {
        setHighlightDate(record.date);
        setTimeout(() => setHighlightDate(null), 3500);
      }
      setActiveJobId(null);
    },
    [refetchTimeline]
  );

  return (
    <div className="min-h-full px-4 py-6 md:px-8 md:py-8 max-w-7xl mx-auto w-full">
      <header className="mb-6">
        <h1 className="text-2xl md:text-3xl font-bold text-zinc-50">
          System Analizy Stanow Psychofizycznych
        </h1>
        <p className="text-sm text-zinc-400 mt-1">
          Nagraj 2 min wideo, sledz codzienne wyniki i trend sub-score'ow.
        </p>
      </header>

      {loadError && (
        <div className="mb-4 rounded-lg border border-red-900 bg-red-950/50 p-3 text-sm text-red-300">
          {loadError}
        </div>
      )}

      <div className="grid gap-4 md:grid-cols-2 mb-4">
        <Recorder onJobStarted={setActiveJobId} />
        <JobStatus jobId={activeJobId} onDone={handleDone} />
      </div>

      <div className="mb-4">
        {loading ? (
          <div className="rounded-xl border border-zinc-800 bg-zinc-900/60 p-8 text-center text-zinc-500">
            Loading timeline...
          </div>
        ) : (
          <Heatmap
            records={records}
            onDayClick={setSelectedDate}
            highlightDate={highlightDate}
          />
        )}
      </div>

      <div className="mb-4">
        {!loading && records.length > 0 && <TrendChart records={records} />}
      </div>

      {selectedDate && (
        <DayDetail
          date={selectedDate}
          onClose={() => setSelectedDate(null)}
        />
      )}
    </div>
  );
}
