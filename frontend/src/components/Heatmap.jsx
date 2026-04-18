"use client";

import { useMemo } from "react";
import { Tooltip } from "react-tooltip";

const MONTH_NAMES = [
  "January", "February", "March", "April", "May", "June",
  "July", "August", "September", "October", "November", "December",
];

function colorForScore(score) {
  if (score == null) return "#efe3c0";
  if (score < 50) return "#e8907d";
  if (score < 70) return "#f4c842";
  return "#8fcaa8";
}

function isoDate(y, m, d) {
  return `${y}-${String(m + 1).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
}

function daysInMonth(year, monthIdx) {
  return new Date(year, monthIdx + 1, 0).getDate();
}

export default function Heatmap({ records, onDayClick }) {
  const scoreByDate = useMemo(() => {
    const m = new Map();
    for (const r of records) m.set(r.date, r.daily_score);
    return m;
  }, [records]);

  const { months, startIso, endIso, currentYear } = useMemo(() => {
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    const start = new Date(today.getFullYear(), today.getMonth() - 2, 1);

    const list = [];
    const cur = new Date(start);
    const last = new Date(today.getFullYear(), today.getMonth(), 1);
    while (cur <= last) {
      list.push({ year: cur.getFullYear(), month: cur.getMonth() });
      cur.setMonth(cur.getMonth() + 1);
    }

    return {
      months: list,
      startIso: isoDate(start.getFullYear(), start.getMonth(), start.getDate()),
      endIso: isoDate(today.getFullYear(), today.getMonth(), today.getDate()),
      currentYear: today.getFullYear(),
    };
  }, []);

  const hasMultipleYears = months.some((m) => m.year !== currentYear);

  return (
    <div className="card p-5">
      <h2 className="font-serif-display text-xl font-semibold text-[var(--foreground)] mb-4">
        Daily score · last 3 months
      </h2>

      <div className="flex flex-col gap-2">
        {months.map(({ year, month }) => {
          const dim = daysInMonth(year, month);
          return (
            <div key={`${year}-${month}`} className="flex items-center gap-3">
              <span className="w-24 shrink-0 text-xs font-semibold uppercase tracking-wide text-[var(--muted)]">
                {MONTH_NAMES[month]}
                {hasMultipleYears && (
                  <span className="ml-1 text-[var(--subtle)]">{year}</span>
                )}
              </span>
              <div className="flex flex-1 gap-[3px]">
                {Array.from({ length: 31 }, (_, i) => {
                  const day = i + 1;
                  if (day > dim) {
                    return <span key={i} className="flex-1 aspect-square" />;
                  }
                  const iso = isoDate(year, month, day);
                  const inWindow = iso >= startIso && iso <= endIso;
                  if (!inWindow) {
                    return <span key={i} className="flex-1 aspect-square" />;
                  }
                  const score = scoreByDate.get(iso);
                  const isToday = iso === endIso;
                  return (
                    <button
                      key={i}
                      type="button"
                      onClick={() => onDayClick?.(iso)}
                      data-tooltip-id="heatmap-tip"
                      data-tooltip-content={
                        score != null ? `${iso}: ${score}` : `${iso}: no data`
                      }
                      className={`flex-1 aspect-square cursor-pointer transition-transform hover:scale-110 hover:outline hover:outline-2 hover:outline-[var(--ink)] active:scale-95 relative animate-fade-in ${
                        isToday
                          ? "outline outline-[3px] outline-offset-[-3px] outline-[#3f6c8a] z-10"
                          : ""
                      }`}
                      style={{
                        backgroundColor: colorForScore(score),
                        animationDelay: `${i * 8}ms`,
                      }}
                      aria-label={isToday ? `${iso} (today)` : iso}
                    />
                  );
                })}
              </div>
            </div>
          );
        })}
      </div>

      <Tooltip id="heatmap-tip" />

      <div className="mt-5 flex flex-wrap items-center gap-2 text-xs font-semibold uppercase tracking-wide animate-fade-in anim-delay-300">
        <span className="brutal-panel-sm bg-[#e8907d] px-3 py-1.5 text-[var(--ink)]">
          Low &lt;50
        </span>
        <span className="brutal-panel-sm bg-[#f4c842] px-3 py-1.5 text-[var(--ink)]">
          Mid 50–70
        </span>
        <span className="brutal-panel-sm bg-[#8fcaa8] px-3 py-1.5 text-[var(--ink)]">
          High &gt;70
        </span>
      </div>
    </div>
  );
}
