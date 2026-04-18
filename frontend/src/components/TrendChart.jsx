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
  { key: "fatigue", label: "Fatigue", color: "#60a5fa" },
  { key: "stress", label: "Stress", color: "#f87171" },
  { key: "cognitive_load", label: "Cognitive Load", color: "#fbbf24" },
  { key: "apathy", label: "Apathy", color: "#a78bfa" },
];

export default function TrendChart({ records }) {
  return (
    <div className="rounded-xl border border-zinc-800 bg-zinc-900/60 p-4 flex flex-col h-full">
      <h2 className="text-lg font-semibold text-zinc-100 mb-3">Trend sub-score'ow</h2>
      <div className="flex-1 min-h-64 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={records} margin={{ left: -10, right: 10, top: 10, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#27272a" />
            <XAxis
              dataKey="date"
              stroke="#71717a"
              fontSize={11}
              tickFormatter={(d) => d.slice(5)}
            />
            <YAxis
              domain={[0, 100]}
              stroke="#71717a"
              fontSize={11}
            />
            <Tooltip
              contentStyle={{
                backgroundColor: "#18181b",
                border: "1px solid #3f3f46",
                borderRadius: "0.5rem",
                color: "#e4e4e7",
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
