'use client';

import { useMemo, useState } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

/**
 * Trend chart component showing 4 sub-scores over time.
 * 
 * Uses Recharts to display fatigue, stress, cognitive load, and apathy
 * as separate lines with toggle visibility.
 */
export default function TrendChart({ records }) {
  const [visibleLines, setVisibleLines] = useState({
    fatigue: true,
    stress: true,
    cognitive_load: true,
    apathy: true,
  });

  // Transform records for chart
  const chartData = useMemo(() => {
    if (!records) return [];
    
    return records.map(record => ({
      date: record.date,
      fatigue: record.fatigue,
      stress: record.stress,
      cognitive_load: record.cognitive_load,
      apathy: record.apathy,
    }));
  }, [records]);

  const toggleLine = (key) => {
    setVisibleLines(prev => ({
      ...prev,
      [key]: !prev[key],
    }));
  };

  const lines = [
    { key: 'fatigue', name: 'Fatigue', color: '#ef4444' },
    { key: 'stress', name: 'Stress', color: '#f97316' },
    { key: 'cognitive_load', name: 'Cognitive Load', color: '#eab308' },
    { key: 'apathy', name: 'Apathy', color: '#8b5cf6' },
  ];

  return (
    <div className="bg-white dark:bg-zinc-900 rounded-lg shadow-lg p-6">
      <h2 className="text-2xl font-bold mb-4 text-zinc-900 dark:text-zinc-50">
        Sub-Score Trends
      </h2>

      {/* Custom Legend with Toggle */}
      <div className="flex flex-wrap gap-4 mb-4">
        {lines.map(line => (
          <button
            key={line.key}
            onClick={() => toggleLine(line.key)}
            className={`flex items-center gap-2 px-3 py-1 rounded-full text-sm font-medium transition-all ${
              visibleLines[line.key]
                ? 'bg-zinc-100 dark:bg-zinc-800 text-zinc-900 dark:text-zinc-50'
                : 'bg-zinc-50 dark:bg-zinc-900 text-zinc-400 dark:text-zinc-600'
            }`}
          >
            <div
              className="w-3 h-3 rounded-full"
              style={{
                backgroundColor: visibleLines[line.key] ? line.color : '#d4d4d8',
              }}
            />
            {line.name}
          </button>
        ))}
      </div>

      {/* Chart */}
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={chartData} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e4e4e7" className="dark:stroke-zinc-700" />
          <XAxis
            dataKey="date"
            tick={{ fill: '#71717a', fontSize: 12 }}
            tickFormatter={(value) => {
              const date = new Date(value);
              return `${date.getMonth() + 1}/${date.getDate()}`;
            }}
          />
          <YAxis
            domain={[0, 100]}
            tick={{ fill: '#71717a', fontSize: 12 }}
            label={{ value: 'Score (0-100)', angle: -90, position: 'insideLeft', fill: '#71717a' }}
          />
          <Tooltip
            contentStyle={{
              backgroundColor: '#18181b',
              border: 'none',
              borderRadius: '8px',
              color: '#fafafa',
            }}
            labelStyle={{ color: '#a1a1aa' }}
          />
          
          {lines.map(line => (
            visibleLines[line.key] && (
              <Line
                key={line.key}
                type="monotone"
                dataKey={line.key}
                stroke={line.color}
                strokeWidth={2}
                dot={{ r: 3 }}
                activeDot={{ r: 5 }}
                name={line.name}
              />
            )
          ))}
        </LineChart>
      </ResponsiveContainer>

      {/* Info text */}
      <div className="mt-4 text-sm text-zinc-600 dark:text-zinc-400">
        <p>Higher scores indicate higher levels of each metric. Click legend items to toggle visibility.</p>
      </div>
    </div>
  );
}

 
