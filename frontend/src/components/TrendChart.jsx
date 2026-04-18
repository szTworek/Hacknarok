"use client";

import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

const SERIES = [
  { key: "fatigue", label: "Fatigue", color: "#7daed4" },
  { key: "stress", label: "Stress", color: "#e8907d" },
  { key: "cognitive_load", label: "Cognitive Load", color: "#e6b52f" },
  { key: "apathy", label: "Apathy", color: "#a997d4" },
];

const TREND_DAYS = 14;

export default function TrendChart({ records }) {
  const recent = records.slice(-TREND_DAYS);
  return (
    <div className="card p-5">
      <h2 className="font-serif-display text-xl font-semibold text-[var(--foreground)] mb-4">
        Sub-scores · last {TREND_DAYS} days
      </h2>
      <div className="h-80 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={recent} margin={{ left: -10, right: 10, top: 10, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e5d9b3" />
            <XAxis
              dataKey="date"
              stroke="#8a8479"
              fontSize={11}
              tickFormatter={(d) => d.slice(5)}
            />
            <YAxis
              domain={[0, 100]}
              stroke="#8a8479"
              fontSize={11}
            />
            <Tooltip
              contentStyle={{
                backgroundColor: "#fff8e6",
                border: "3px solid #1f1d1a",
                borderRadius: "0.75rem",
                boxShadow: "4px 4px 0 0 #1f1d1a",
                color: "#1f1d1a",
              }}
            />
            <Legend />
            {SERIES.map((s) => (
              <Line
                key={s.key}
                type="monotone"
                dataKey={s.key}
                stroke={s.color}
                strokeWidth={2}
                dot={false}
                name={s.label}
              />
            ))}
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
