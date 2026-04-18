'use client';

import { useMemo } from 'react';
import CalendarHeatmap from 'react-calendar-heatmap';
import 'react-calendar-heatmap/dist/styles.css';

/**
 * Calendar heatmap component for daily scores.
 * 
 * Shows last 60 days with color-coded scores:
 * - Red: score < 50 (poor)
 * - Yellow: score 50-70 (moderate)
 * - Green: score > 70 (good)
 */
export default function Heatmap({ records, onDayClick, highlightDate }) {
  // Transform records into heatmap format
  const heatmapData = useMemo(() => {
    if (!records) return [];
    
    return records.map(record => ({
      date: record.date,
      count: record.daily_score,
    }));
  }, [records]);

  // Calculate date range (last 60 days)
  const endDate = new Date();
  const startDate = new Date();
  startDate.setDate(startDate.getDate() - 60);

  const getColorClass = (value) => {
    if (!value || value.count === undefined) return 'color-empty';
    
    const score = value.count;
    if (score < 50) return 'color-scale-1'; // Red
    if (score < 60) return 'color-scale-2'; // Orange
    if (score < 70) return 'color-scale-3'; // Yellow
    if (score < 80) return 'color-scale-4'; // Light green
    return 'color-scale-5'; // Green
  };

  const handleClick = (value) => {
    if (value && value.date && onDayClick) {
      onDayClick(value.date);
    }
  };

  return (
    <div className="bg-white dark:bg-zinc-900 rounded-lg shadow-lg p-6">
      <h2 className="text-2xl font-bold mb-4 text-zinc-900 dark:text-zinc-50">
        Daily Score Timeline
      </h2>

      <div className="heatmap-container">
        <CalendarHeatmap
          startDate={startDate}
          endDate={endDate}
          values={heatmapData}
          classForValue={getColorClass}
          onClick={handleClick}
          tooltipDataAttrs={(value) => {
            if (!value || !value.date) {
              return { 'data-tip': 'No data' };
            }
            return {
              'data-tip': `${value.date}: Score ${value.count}/100`,
            };
          }}
          showWeekdayLabels
        />
      </div>

      {/* Legend */}
      <div className="mt-4 flex items-center justify-between text-sm">
        <span className="text-zinc-600 dark:text-zinc-400">Less</span>
        <div className="flex gap-1">
          <div className="w-4 h-4 rounded color-empty border border-zinc-300 dark:border-zinc-600"></div>
          <div className="w-4 h-4 rounded color-scale-1"></div>
          <div className="w-4 h-4 rounded color-scale-2"></div>
          <div className="w-4 h-4 rounded color-scale-3"></div>
          <div className="w-4 h-4 rounded color-scale-4"></div>
          <div className="w-4 h-4 rounded color-scale-5"></div>
        </div>
        <span className="text-zinc-600 dark:text-zinc-400">More</span>
      </div>

      <style jsx global>{`
        .heatmap-container {
          font-size: 12px;
        }

        .react-calendar-heatmap {
          width: 100%;
        }

        .react-calendar-heatmap text {
          font-size: 10px;
          fill: #71717a;
        }

        .dark .react-calendar-heatmap text {
          fill: #a1a1aa;
        }

        .react-calendar-heatmap .color-empty {
          fill: #e4e4e7;
        }

        .dark .react-calendar-heatmap .color-empty {
          fill: #3f3f46;
        }

        .react-calendar-heatmap .color-scale-1 {
          fill: #ef4444;
        }

        .react-calendar-heatmap .color-scale-2 {
          fill: #f97316;
        }

        .react-calendar-heatmap .color-scale-3 {
          fill: #eab308;
        }

        .react-calendar-heatmap .color-scale-4 {
          fill: #84cc16;
        }

        .react-calendar-heatmap .color-scale-5 {
          fill: #22c55e;
        }

        .react-calendar-heatmap rect {
          cursor: pointer;
          transition: opacity 0.2s;
        }

        .react-calendar-heatmap rect:hover {
          opacity: 0.8;
          stroke: #18181b;
          stroke-width: 2;
        }

        .dark .react-calendar-heatmap rect:hover {
          stroke: #fafafa;
        }

        ${highlightDate ? `
          .react-calendar-heatmap rect[data-date="${highlightDate}"] {
            animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) 3;
            stroke: #3b82f6;
            stroke-width: 2;
          }

          @keyframes pulse {
            0%, 100% {
              opacity: 1;
            }
            50% {
              opacity: 0.5;
            }
          }
        ` : ''}
      `}</style>
    </div>
  );
}

 
