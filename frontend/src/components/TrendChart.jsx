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
  { key: "fatigue", label: "Fatigue", color: "#16a34a" },
  { key: "stress", label: "Stress", color: "#f59e0b" },
  { key: "cognitive_load", label: "Cognitive Load", color: "#0f766e" },
  { key: "apathy", label: "Apathy", color: "#65a30d" },
];

export default function TrendChart({ records }) {
  return (
    <div className="flex h-full flex-col rounded-[1.75rem] border border-emerald-100 bg-white/85 p-5 shadow-[0_12px_40px_rgba(22,101,52,0.08)] backdrop-blur">
      <div className="mb-4">
        <p className="text-xs font-semibold uppercase tracking-[0.24em] text-emerald-700">
          Trend overview
        </p>
        <h2 className="mt-2 text-xl font-semibold text-slate-900">Trend sub-score'ów</h2>
        <p className="mt-1 text-sm leading-6 text-slate-600">
          Porównaj zmiany poziomu stresu, zmęczenia, obciążenia poznawczego i apatii.
        </p>
      </div>

      <div className="min-h-72 w-full flex-1 rounded-[1.5rem] border border-emerald-100 bg-gradient-to-br from-white via-emerald-50/30 to-emerald-50/70 p-3">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={records} margin={{ left: -18, right: 12, top: 10, bottom: 8 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#d1fae5" />
            <XAxis
              dataKey="date"
              stroke="#64748b"
              fontSize={11}
              tickFormatter={(d) => d.slice(5)}
              tickLine={false}
              axisLine={false}
            />
            <YAxis
              domain={[0, 100]}
              stroke="#64748b"
              fontSize={11}
              tickLine={false}
              axisLine={false}
            />
            <Tooltip
              contentStyle={{
                backgroundColor: "#ffffff",
                border: "1px solid #bbf7d0",
                borderRadius: "1rem",
                color: "#0f172a",
                boxShadow: "0 12px 30px rgba(22, 101, 52, 0.12)",
              }}
            />
            <Legend wrapperStyle={{ paddingTop: 12 }} />
            {SERIES.map((s) => (
              <Line
                key={s.key}
                type="monotone"
                dataKey={s.key}
                stroke={s.color}
                strokeWidth={2.5}
                dot={false}
                activeDot={{ r: 5, strokeWidth: 0, fill: s.color }}
                name={s.label}
              />
            ))}
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}

// Made with Bob
