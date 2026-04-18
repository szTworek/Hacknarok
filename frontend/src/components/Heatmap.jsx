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
      <h2 className="font-serif-display text-xl font-semibold text-[var(--foreground)] mb-4">
        Daily Score (ostatnie 60 dni)
      </h2>

      <CalendarHeatmap
        startDate={startDate}
        endDate={today}
        values={values}
        showWeekdayLabels
        gutterSize={4}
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

      <div className="mt-4 flex flex-wrap items-center gap-2 text-xs font-semibold uppercase tracking-wide">
        <span className="brutal-panel-sm bg-[#e8907d] px-3 py-1.5 text-[var(--ink)]">
          Niski &lt;50
        </span>
        <span className="brutal-panel-sm bg-[#f4c842] px-3 py-1.5 text-[var(--ink)]">
          Średni 50–70
        </span>
        <span className="brutal-panel-sm bg-[#8fcaa8] px-3 py-1.5 text-[var(--ink)]">
          Wysoki &gt;70
        </span>
      </div>
    </div>
  );
}
