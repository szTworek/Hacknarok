"use client";

const EMOTION_ORDER = [
  { key: "happy", label: "Happy", color: "#f6c744" },
  { key: "surprise", label: "Surprise", color: "#8fcaa8" },
  { key: "neutral", label: "Neutral", color: "#9aa0a6" },
  { key: "sad", label: "Sad", color: "#6ba4d6" },
  { key: "fear", label: "Fear", color: "#a383d1" },
  { key: "disgust", label: "Disgust", color: "#7ba884" },
  { key: "anger", label: "Anger", color: "#d97a6c" },
  { key: "contempt", label: "Contempt", color: "#c9a664" },
];

function polar(cx, cy, r, angle) {
  return [cx + r * Math.cos(angle), cy + r * Math.sin(angle)];
}

export default function EmotionRadar({ distribution }) {
  if (!distribution) return null;

  const points = EMOTION_ORDER.map((e) => ({
    ...e,
    value: Math.max(0, Math.min(1, Number(distribution[e.key]) || 0)),
  }));

  const maxValue = Math.max(...points.map((p) => p.value), 0.01);
  const scale = maxValue > 0 ? 1 / maxValue : 1;

  const size = 320;
  const cx = size / 2;
  const cy = size / 2;
  const radius = size / 2 - 40;
  const axes = EMOTION_ORDER.length;

  const polygonPoints = points.map((p, i) => {
    const angle = (i / axes) * 2 * Math.PI - Math.PI / 2;
    const r = radius * p.value * scale;
    const [x, y] = polar(cx, cy, r, angle);
    return { ...p, angle, x, y };
  });

  const polygon = polygonPoints.map((p) => `${p.x},${p.y}`).join(" ");
  const rings = [0.25, 0.5, 0.75, 1.0];

  const sortedForList = [...points].sort((a, b) => b.value - a.value);

  return (
    <div className="mt-6 card p-6 animate-fade-in-up">
      <h3 className="font-serif-display text-lg font-semibold text-[var(--foreground)] mb-1">
        Emotion radar
      </h3>
      <p className="text-xs text-[var(--muted)] mb-4">
        8-class facial emotion distribution from RepVGG (normalized to peak).
      </p>
      <div className="flex flex-col md:flex-row gap-6 items-center">
        <svg
          width={size}
          height={size}
          viewBox={`0 0 ${size} ${size}`}
          className="shrink-0"
        >
          {rings.map((r) => (
            <polygon
              key={r}
              points={EMOTION_ORDER.map((_, i) => {
                const angle = (i / axes) * 2 * Math.PI - Math.PI / 2;
                const [x, y] = polar(cx, cy, radius * r, angle);
                return `${x},${y}`;
              }).join(" ")}
              fill="none"
              stroke="var(--border)"
              strokeWidth="1"
            />
          ))}
          {EMOTION_ORDER.map((_, i) => {
            const angle = (i / axes) * 2 * Math.PI - Math.PI / 2;
            const [x, y] = polar(cx, cy, radius, angle);
            return (
              <line
                key={i}
                x1={cx}
                y1={cy}
                x2={x}
                y2={y}
                stroke="var(--border)"
                strokeWidth="1"
              />
            );
          })}
          <polygon
            points={polygon}
            fill="#f6c744"
            fillOpacity="0.35"
            stroke="#e0a820"
            strokeWidth="2"
          />
          {polygonPoints.map((p) => (
            <circle key={p.key} cx={p.x} cy={p.y} r={3} fill={p.color} />
          ))}
          {EMOTION_ORDER.map((e, i) => {
            const angle = (i / axes) * 2 * Math.PI - Math.PI / 2;
            const [x, y] = polar(cx, cy, radius + 18, angle);
            return (
              <text
                key={e.key}
                x={x}
                y={y}
                textAnchor="middle"
                dominantBaseline="middle"
                fontSize="11"
                fill="var(--muted)"
              >
                {e.label}
              </text>
            );
          })}
        </svg>
        <div className="w-full md:w-auto flex-1 grid grid-cols-2 gap-1 text-sm">
          {sortedForList.map((e) => (
            <div
              key={e.key}
              className="flex justify-between gap-2 px-2 py-1 border-b border-[var(--border)]/70"
            >
              <span className="text-[var(--muted)] flex items-center gap-2">
                <span
                  className="inline-block w-2 h-2 rounded-full"
                  style={{ backgroundColor: e.color }}
                />
                {e.label}
              </span>
              <span className="font-mono text-[var(--foreground)]">
                {e.value.toFixed(3)}
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
