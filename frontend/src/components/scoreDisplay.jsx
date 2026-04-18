"use client";

export function scoreColor(score) {
  if (score < 50) return "bg-[#e8907d]";
  if (score < 70) return "bg-[#f4c842]";
  return "bg-[#8fcaa8]";
}

export function scoreTextColor(score) {
  if (score < 50) return "text-[#c06450]";
  if (score < 70) return "text-[#b8901f]";
  return "text-[#5fa683]";
}

const CATEGORY_BG = {
  fatigue: "bg-[#dce9f2]",
  stress: "bg-[#f6d9cf]",
  cognitive_load: "bg-[#f9ecc2]",
  apathy: "bg-[#e2daf0]",
};

export function ProgressBar({ label, value, tone }) {
  return (
    <div>
      <div className="flex justify-between text-xs text-[var(--muted)] mb-1.5">
        <span className="font-medium">{label}</span>
        <span className="font-mono text-[var(--foreground)]">{value}</span>
      </div>
      <div className={`h-2 w-full rounded-full overflow-hidden ${tone ?? "bg-[var(--surface-muted)]"}`}>
        <div
          className={`h-full rounded-full ${scoreColor(100 - value)}`}
          style={{ width: `${value}%` }}
        />
      </div>
    </div>
  );
}

export function Field({ label, value }) {
  return (
    <div className="flex justify-between text-xs py-1.5 border-b border-[var(--border)]/70">
      <span className="text-[var(--muted)]">{label}</span>
      <span className="font-mono text-[var(--foreground)]">{value}</span>
    </div>
  );
}

export function RecordDetails({ record }) {
  return (
    <>
      <div className="mb-6 card-muted p-6 text-center">
        <p className="text-xs uppercase tracking-wide text-[var(--subtle)] mb-2">Daily Score</p>
        <p className={`font-serif-display text-7xl font-semibold ${scoreTextColor(record.daily_score)}`}>
          {record.daily_score}
        </p>
      </div>

      <div className="mb-6 space-y-4">
        <h3 className="font-serif-display text-lg font-semibold text-[var(--foreground)]">Sub-score</h3>
        <ProgressBar label="Fatigue" value={record.fatigue} tone={CATEGORY_BG.fatigue} />
        <ProgressBar label="Stress" value={record.stress} tone={CATEGORY_BG.stress} />
        <ProgressBar label="Cognitive Load" value={record.cognitive_load} tone={CATEGORY_BG.cognitive_load} />
        <ProgressBar label="Apathy" value={record.apathy} tone={CATEGORY_BG.apathy} />
      </div>

      <div>
        <h3 className="font-serif-display text-lg font-semibold text-[var(--foreground)] mb-3">
          Raw signals
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="brutal-panel bg-[#dce9f2] p-4">
            <h4 className="text-xs font-semibold uppercase tracking-wide text-[#3f6c8a] mb-2">Video</h4>
            <Field label="PERCLOS" value={record.raw_features.perclos} />
            <Field label="Blink rate" value={record.raw_features.blink_rate} />
            <Field
              label="Top emotion"
              value={
                Object.entries(record.raw_features.emotion_distribution)
                  .sort((a, b) => b[1] - a[1])[0]?.[0] || "-"
              }
            />
          </div>
          <div className="brutal-panel bg-[#f9ecc2] p-4">
            <h4 className="text-xs font-semibold uppercase tracking-wide text-[#8a6d1f] mb-2">Audio</h4>
            <Field label="Jitter" value={record.raw_features.jitter} />
            <Field label="Shimmer" value={record.raw_features.shimmer} />
            <Field label="F0 variance" value={record.raw_features.f0_variance} />
            <Field label="Speech rate" value={record.raw_features.speech_rate_wpm} />
            <Field label="Arousal" value={record.raw_features.arousal} />
            <Field label="Valence" value={record.raw_features.valence} />
          </div>
          <div className="brutal-panel bg-[#e2daf0] p-4">
            <h4 className="text-xs font-semibold uppercase tracking-wide text-[#6a5a8f] mb-2">Text</h4>
            <Field label="Pause ratio" value={record.raw_features.pause_ratio} />
            <Field label="Fillers" value={record.raw_features.filler_count} />
            <Field label="Stress markers" value={record.raw_features.stress_markers} />
            <Field label="Sentiment" value={record.raw_features.sentiment} />
          </div>
        </div>
      </div>
    </>
  );
}
