"use client";

import { useMemo } from "react";
import CalendarHeatmap from "react-calendar-heatmap";
import { Tooltip } from "react-tooltip";
import "react-calendar-heatmap/dist/styles.css";

function classForScore(score) {
  if (score == null) return "heat-empty";
  if (score < 50) return "heat-red";
  if (score < 70) return "heat-yellow";
  return "heat-green";
}

export default function Heatmap({ records, onDayClick }) {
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
    <div className="card p-5">
      <div className="flex items-center justify-between mb-4">
        <h2 className="font-serif-display text-xl font-semibold text-[var(--foreground)]">
          Daily Score (ostatnie 60 dni)
        </h2>
        <div className="flex items-center gap-3 text-xs text-[var(--muted)]">
          <span className="flex items-center gap-1"><span className="inline-block h-3 w-3 rounded-sm bg-[#e8907d]" /> &lt;50</span>
          <span className="flex items-center gap-1"><span className="inline-block h-3 w-3 rounded-sm bg-[#f4c842]" /> 50–70</span>
          <span className="flex items-center gap-1"><span className="inline-block h-3 w-3 rounded-sm bg-[#8fcaa8]" /> &gt;70</span>
        </div>
      </div>

      <CalendarHeatmap
        startDate={startDate}
        endDate={today}
        values={values}
        showWeekdayLabels
        classForValue={(v) => {
          if (!v) return "heat-empty";
          return classForScore(v.score);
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
