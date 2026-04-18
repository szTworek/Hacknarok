"use client";

import { useMemo } from "react";
import CalendarHeatmap from "react-calendar-heatmap";
import { Tooltip } from "react-tooltip";
import "react-calendar-heatmap/dist/styles.css";

function classForScore(score) {
  if (score == null) return "heat-empty";
  if (score < 40) return "heat-low";
  if (score < 60) return "heat-mid";
  if (score < 80) return "heat-high";
  return "heat-peak";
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

  const completedDays = values.filter((item) => item.score != null).length;
  const averageScore =
    completedDays > 0
      ? Math.round(values.reduce((sum, item) => sum + (item.score ?? 0), 0) / completedDays)
      : null;

  return (
    <div className="rounded-[1.75rem] border border-emerald-100 bg-white/85 p-5 shadow-[0_12px_40px_rgba(22,101,52,0.08)] backdrop-blur">
      <div className="mb-5 flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.24em] text-emerald-700">
            Daily activity map
          </p>
          <h2 className="mt-2 text-xl font-semibold text-slate-900">
            Heatmapa dobrostanu z ostatnich 60 dni
          </h2>
          <p className="mt-1 text-sm leading-6 text-slate-600">
            Kliknij wybrany dzień, aby przejść do szczegółowego podsumowania analizy.
          </p>
        </div>

        <div className="grid grid-cols-2 gap-3 sm:min-w-72">
          <div className="rounded-2xl border border-emerald-100 bg-emerald-50/80 px-4 py-3">
            <p className="text-xs uppercase tracking-[0.2em] text-emerald-700">Dni z analizą</p>
            <p className="mt-2 text-2xl font-semibold text-slate-900">{completedDays}</p>
          </div>
          <div className="rounded-2xl border border-emerald-100 bg-emerald-50/80 px-4 py-3">
            <p className="text-xs uppercase tracking-[0.2em] text-emerald-700">Średni wynik</p>
            <p className="mt-2 text-2xl font-semibold text-slate-900">
              {averageScore ?? "—"}
            </p>
          </div>
        </div>
      </div>

      <div className="overflow-x-auto rounded-[1.5rem] border border-emerald-100 bg-gradient-to-br from-emerald-50 via-white to-emerald-50/60 p-4">
        <div className="min-w-[720px]">
          <CalendarHeatmap
            startDate={startDate}
            endDate={today}
            values={values}
            showWeekdayLabels
            gutterSize={6}
            classForValue={(v) => {
              if (!v) return "heat-empty";
              return classForScore(v.score);
            }}
            tooltipDataAttrs={(v) => {
              if (!v || !v.date) {
                return {
                  "data-tooltip-id": "heatmap-tip",
                  "data-tooltip-content": "Brak danych",
                };
              }

              return {
                "data-tooltip-id": "heatmap-tip",
                "data-tooltip-content": `${v.date} • wynik ${v.score}`,
              };
            }}
            onClick={(v) => {
              if (v && v.date) onDayClick?.(v.date);
            }}
          />
        </div>
      </div>

      <div className="mt-4 flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
        <div className="flex flex-wrap items-center gap-3 text-xs text-slate-600">
          <span className="font-medium text-slate-700">Legenda</span>
          <span className="flex items-center gap-2 rounded-full border border-emerald-100 bg-white px-3 py-1.5">
            <span className="inline-block h-3 w-3 rounded-full bg-[#dcefe0]" />
            Brak danych
          </span>
          <span className="flex items-center gap-2 rounded-full border border-emerald-100 bg-white px-3 py-1.5">
            <span className="inline-block h-3 w-3 rounded-full bg-[#86efac]" />
            0–39
          </span>
          <span className="flex items-center gap-2 rounded-full border border-emerald-100 bg-white px-3 py-1.5">
            <span className="inline-block h-3 w-3 rounded-full bg-[#4ade80]" />
            40–59
          </span>
          <span className="flex items-center gap-2 rounded-full border border-emerald-100 bg-white px-3 py-1.5">
            <span className="inline-block h-3 w-3 rounded-full bg-[#16a34a]" />
            60–79
          </span>
          <span className="flex items-center gap-2 rounded-full border border-emerald-100 bg-white px-3 py-1.5">
            <span className="inline-block h-3 w-3 rounded-full bg-[#166534]" />
            80–100
          </span>
        </div>

        <p className="text-xs text-slate-500">
          Intensywniejsza zieleń oznacza wyższy dzienny wynik.
        </p>
      </div>

      <Tooltip
        id="heatmap-tip"
        className="!rounded-xl !bg-slate-900 !px-3 !py-2 !text-xs !text-white !shadow-lg"
      />
    </div>
  );
}

// Made with Bob
