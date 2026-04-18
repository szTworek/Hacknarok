"use client";

import { useEffect, useMemo, useState } from "react";
import CalendarHeatmap from "react-calendar-heatmap";
import { Tooltip } from "react-tooltip";
import "react-calendar-heatmap/dist/styles.css";

function classForScore(score) {
  if (score == null) return "heat-empty";
  if (score < 50) return "heat-red";
  if (score < 70) return "heat-yellow";
  return "heat-green";
}

export default function Heatmap({ records, onDayClick, highlightDate }) {
  const [pulsing, setPulsing] = useState(null);

  useEffect(() => {
    if (!highlightDate) return;
    setPulsing(highlightDate);
    const t = setTimeout(() => setPulsing(null), 3000);
    return () => clearTimeout(t);
  }, [highlightDate]);

  const values = useMemo(
    () =>
      records.map((r) => ({
        date: r.date,
        score: r.daily_score,
      })),
    [records]
  );

  const today = new Date();
  const startDate = new Date(today);
  startDate.setDate(today.getDate() - 60);

  return (
    <div className="rounded-xl border border-zinc-800 bg-zinc-900/60 p-4">
      <div className="flex items-center justify-between mb-3">
        <h2 className="text-lg font-semibold text-zinc-100">Daily Score (ostatnie 60 dni)</h2>
        <div className="flex items-center gap-3 text-xs text-zinc-400">
          <span className="flex items-center gap-1"><span className="inline-block h-3 w-3 rounded-sm bg-red-500" /> &lt;50</span>
          <span className="flex items-center gap-1"><span className="inline-block h-3 w-3 rounded-sm bg-yellow-500" /> 50–70</span>
          <span className="flex items-center gap-1"><span className="inline-block h-3 w-3 rounded-sm bg-emerald-500" /> &gt;70</span>
        </div>
      </div>

      <CalendarHeatmap
        startDate={startDate}
        endDate={today}
        values={values}
        showWeekdayLabels
        classForValue={(v) => {
          if (!v) return "heat-empty";
          const base = classForScore(v.score);
          return pulsing && v.date === pulsing ? `${base} heat-pulse` : base;
        }}
        tooltipDataAttrs={(v) => {
          if (!v || !v.date) return { "data-tooltip-id": "heatmap-tip" };
          return {
            "data-tooltip-id": "heatmap-tip",
            "data-tooltip-content": `${v.date}: ${v.score}`,
          };
        }}
        onClick={(v) => {
          if (v && v.date) onDayClick?.(v.date);
        }}
      />
      <Tooltip id="heatmap-tip" />
    </div>
  );
}
