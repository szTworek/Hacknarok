"use client";

const TRAIT_ORDER = [
  { key: "positivity", label: "Positivity" },
  { key: "energy", label: "Energy" },
  { key: "engagement", label: "Engagement" },
  { key: "focus", label: "Focus" },
  { key: "emotional_stability", label: "Stability" },
  { key: "expressiveness", label: "Expressiveness" },
  { key: "fatigue", label: "Fatigue" },
];

function polar(cx, cy, r, angle) {
  return [cx + r * Math.cos(angle), cy + r * Math.sin(angle)];
}

function TopTable({ title, dist }) {
  const entries = Object.entries(dist || {})
    .filter(([, v]) => typeof v === "number")
    .sort((a, b) => b[1] - a[1])
    .slice(0, 5);
  if (entries.length === 0) return null;
  return (
    <div className="brutal-panel bg-[var(--surface-muted)] p-4">
      <h4 className="text-xs font-semibold uppercase tracking-wide text-[var(--muted)] mb-2">
        {title}
      </h4>
      {entries.map(([k, v]) => (
        <div
          key={k}
          className="flex justify-between text-xs py-1 border-b border-[var(--border)]/70 last:border-0"
        >
          <span className="text-[var(--muted)] truncate mr-2">{k}</span>
          <span className="font-mono text-[var(--foreground)]">
            {Number(v).toFixed(3)}
          </span>
        </div>
      ))}
    </div>
  );
}

export default function TraitsRadar({ traits }) {
  if (!traits) return null;

  const size = 320;
  const cx = size / 2;
  const cy = size / 2;
  const radius = size / 2 - 40;
  const axes = TRAIT_ORDER.length;

  const points = TRAIT_ORDER.map((t, i) => {
    const value = Math.max(0, Math.min(1, Number(traits[t.key]) || 0));
    const angle = (i / axes) * 2 * Math.PI - Math.PI / 2;
    return { ...t, value, angle, ...polarObj(cx, cy, radius * value, angle) };
  });

  const polygon = points.map((p) => `${p.x},${p.y}`).join(" ");
  const rings = [0.25, 0.5, 0.75, 1.0];

  return (
    <div className="mt-6 card p-6 animate-fade-in-up">
      <h3 className="font-serif-display text-lg font-semibold text-[var(--foreground)] mb-1">
        Heuristic radar
      </h3>
      <p className="text-xs text-[var(--muted)] mb-4">
        Secondary 7-trait model (from heuristic.py). Shown alongside the 4 sub-score.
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
              points={TRAIT_ORDER.map((_, i) => {
                const angle = (i / axes) * 2 * Math.PI - Math.PI / 2;
                const [x, y] = polar(cx, cy, radius * r, angle);
                return `${x},${y}`;
              }).join(" ")}
              fill="none"
              stroke="var(--border)"
              strokeWidth="1"
            />
          ))}
          {TRAIT_ORDER.map((_, i) => {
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
            fill="#8fcaa8"
            fillOpacity="0.35"
            stroke="#5fa683"
            strokeWidth="2"
          />
          {points.map((p, i) => (
            <circle key={i} cx={p.x} cy={p.y} r={3} fill="#5fa683" />
          ))}
          {TRAIT_ORDER.map((t, i) => {
            const angle = (i / axes) * 2 * Math.PI - Math.PI / 2;
            const [x, y] = polar(cx, cy, radius + 18, angle);
            return (
              <text
                key={t.key}
                x={x}
                y={y}
                textAnchor="middle"
                dominantBaseline="middle"
                fontSize="11"
                fill="var(--muted)"
              >
                {t.label}
              </text>
            );
          })}
        </svg>
        <div className="w-full md:w-auto flex-1 grid grid-cols-2 gap-1 text-sm">
          {TRAIT_ORDER.map((t) => (
            <div
              key={t.key}
              className="flex justify-between gap-2 px-2 py-1 border-b border-[var(--border)]/70"
            >
              <span className="text-[var(--muted)]">{t.label}</span>
              <span className="font-mono text-[var(--foreground)]">
                {(Number(traits[t.key]) || 0).toFixed(3)}
              </span>
            </div>
          ))}
        </div>
      </div>

      <div className="mt-6 grid grid-cols-1 md:grid-cols-2 gap-4">
        <TopTable title="Top emotions (8-class)" dist={traits.emotion_distribution_8} />
        <TopTable title="MentalRoBERTa" dist={traits.mental_distribution} />
      </div>
    </div>
  );
}

function polarObj(cx, cy, r, angle) {
  const [x, y] = polar(cx, cy, r, angle);
  return { x, y };
}
